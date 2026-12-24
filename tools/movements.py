#!/usr/bin/env python3
"""Single, dated postings on the current accounts of one month: who pays whom, when and how. Used by month.py from January 1974 on.

Usage: movements.py YYYY-MM            shows what the month would look like, changes nothing
       movements.py YYYY-MM ACCOUNT    shows one account

Every customer has fixed habits, drawn once from the account number: work, wage, employer, pay day, rent, check card. Every firm has a
trade with its own season. Money goes round: a wage leaves the employer's account on the day it reaches the employee, if both are with
us; otherwise it goes to or comes from another bank. All wages, prices and shares are assumptions of the simulation, see docs/09.
Nothing single is stored: the same month always gives the same postings, and month.py keeps the totals."""
import bisect, collections, datetime as dt, math, random, sys
from books import *

GUARANTEE = 300 * DM                                    # eurocheque with card, since 1972
WAGES = {1974: 1150, 1975: 1230, 1976: 1300, 1977: 1380}                                    # median net monthly wage in DM; add a year when it begins
# trade: share of sales in cash, share by check, wages and goods as shares of sales, season January to December
TRADE = {'Bäckerei': (.92, .02, .30, .42, '98 98 100 102 100 98 96 96 100 102 102 110'), 'Metzgerei': (.88, .05, .22, .55, '96 96 102 104 102 100 96 94 100 100 100 114'),
 'Drogerie': (.85, .08, .18, .60, '92 92 96 100 102 104 104 98 96 96 100 120'), 'Textilhaus': (.62, .28, .20, .58, '98 76 98 102 100 92 98 80 98 108 112 138'),
 'Schuhhaus': (.66, .24, .20, .58, '92 74 106 110 104 94 96 82 104 108 110 120'), 'Gasthof': (.90, .06, .32, .40, '84 90 92 100 112 114 118 114 106 98 86 86'),
 'Autohaus': (.12, .38, .18, .68, '78 86 118 122 116 110 98 88 98 100 94 92'), 'Landhandel': (.18, .30, .12, .74, '70 84 124 122 108 96 104 126 122 104 76 64'),
 'Gärtnerei': (.55, .20, .36, .34, '56 66 106 142 158 114 84 78 92 96 104 104'), 'Elektro': (.30, .26, .34, .44, '94 92 96 96 98 98 96 92 102 106 112 118'),
 'Tischlerei': (.10, .30, .40, .38, '82 84 96 104 108 108 104 92 108 110 108 96'), 'Schlosserei': (.08, .28, .42, .36, '86 88 98 104 106 106 102 92 106 108 106 98'),
 'Malerbetrieb': (.10, .28, .50, .24, '62 68 94 112 122 122 118 104 116 110 98 74'), 'Sanitär': (.10, .28, .38, .40, '94 90 94 98 100 102 100 94 106 110 110 102'),
 'Dachdeckerei': (.06, .28, .46, .32, '54 58 90 114 124 124 120 106 124 122 98 66'), 'Baugeschäft': (.03, .22, .44, .34, '52 56 86 108 122 126 122 110 124 122 102 70'),
 'Druckerei': (.04, .24, .36, .38, '96 94 100 100 98 96 88 86 102 110 118 112'), 'Spedition': (.02, .16, .38, .34, '92 92 102 102 102 102 96 92 106 110 108 96'),
 'Holzwerk': (.04, .18, .32, .46, '80 84 98 106 110 112 106 94 110 110 102 88'), 'Maschinenbau': (.01, .14, .38, .38, '88 92 104 100 100 106 92 86 106 106 106 114')}
DAILY = ('Bäckerei', 'Metzgerei', 'Gasthof', 'Drogerie', 'Textilhaus', 'Schuhhaus', 'Gärtnerei')
# share of sales abroad, share of goods from abroad
ABROAD = {'Maschinenbau': (.28, .08), 'Holzwerk': (.12, .22), 'Textilhaus': (0, .16), 'Schuhhaus': (0, .20), 'Spedition': (.10, .06), 'Landhandel': (.03, .08), 'Druckerei': (.04, .03)}
SHOPS = DAILY + ('Autohaus', 'Elektro')
# what private customers spend in a month compared with an average one
MOOD = [.94, .93, .98, 1.0, 1.0, 1.02, 1.12, 1.04, .97, .99, 1.03, 1.18]

class Item:
    """One movement of money. An empty side is another bank, the post office or cash."""
    __slots__ = ('day', 'debit', 'credit', 'pf', 'kind', 'must', 'no', 'free', 'late', 'desk')
    def __init__(self, day, debit, credit, pf, kind, must=False, no='', free=False, late=False):
        self.day, self.debit, self.credit, self.pf, self.kind, self.must = day, debit, credit, int(pf), kind, must
        self.no, self.free, self.late = no, free, late      # number of the check; released in spite of a block; comes from a decision of the morning
        self.desk = ''      # decided at a screen before the evening: J, or why it was refused

# The branches whose counters post at the screen, and since when (decision 61, released by both boards stage by stage)
COUNTERS = {'G1': '1976-06-01', 'E1': '1976-07-05', 'E2': '1976-07-05', 'G2': '1976-09-06', 'G3': '1976-09-06', 'G4': '1976-09-06', 'E3': '1976-09-06', 'G5': '1976-09-13', 'G6': '1976-09-20',
    'R1': '1976-10-11', 'R2': '1976-10-18', 'R3': '1976-10-25', 'R4': '1976-11-08', 'R5': '1976-11-15', 'R6': '1976-11-22'}
AT_THE_DESK = 'EINZAHLUNG', 'AUSZAHLUNG', 'BARSCHECK'
# Days whose counter business is really played at the terminals, morning to evening (system/kasse/week.sh). On all other days the evening run gets the same postings as orders already paid (F).
LIVE = {'1976-06-01', '1976-06-02', '1976-06-03', '1976-06-04', '1976-07-05', '1976-07-06', '1976-07-07', '1976-07-08', '1976-09-06', '1976-09-07', '1976-11-22', '1976-11-23', '1977-08-01'}
_played = Path(__file__).resolve().parent.parent / 'sim/bank/played-days.csv'      # days that became played ones because the clock was stopped in them (system/run-month.sh)
if _played.exists(): LIVE |= set(_played.read_text().split()[1:])
def trade(name): return next((t for t in TRADE if t in name), 'Elektro')

def habits(k, a, c, seed):
    """What never changes about an account, or only with age."""
    r = random.Random(f'{seed}/{k}/habits')
    if a['product'] == 'GB':
        t = trade(c['name']); size = r.lognormvariate(-.3, .77); lim = int(a['limit_pf'])
        aim = -lim * r.uniform(.35, .95) if lim and r.random() < .72 else 38000 * DM * size * r.lognormvariate(-1.05, .8)      # some live on their overdraft
        return dict(trade=t, size=size, sales=38000 * size, payday=r.choice((15, 31, 31)), rent=r.random() < .6, own=r.uniform(.05, .12), aim=aim, abroad=t in ABROAD and r.random() < .3 + .3 * size)
    age = 1974 - int((c['born'] or '1930')[:4]); work = 'youth' if age < 18 else 'pension' if age > 63 or (age > 60 and r.random() < .6) else 'wage' if r.random() < .72 else 'other'
    wage = {'youth': 60, 'pension': 720, 'other': 480}.get(work, 1150) * r.lognormvariate(0, .32)
    return dict(work=work, wage=wage, payday=r.choices((15, 31, 'both'), (30, 58, 12))[0], rent=round(wage * r.uniform(.17, .27) / 5) * 5 if work in ('wage', 'pension') and r.random() < .6 else 0,
                rentby=r.choice(('DAUERAUFTRAG', 'DAUERAUFTRAG', 'UEBERWEISUNG')), debit=r.random() < .35, card=work != 'youth' and r.random() < .42, cash=r.choice((2, 3, 3, 4, 5)),
                keep=-.25 if r.random() < .13 and int(a['limit_pf']) else r.lognormvariate(.3, .6), phone=r.random() < .4, turn=r.randrange(3))

def paying_accounts(ks, acc):
    """The current account that pays a customer's loans: the oldest one. {(customer, product): account}"""
    out = {}
    for k in sorted(ks, key=lambda k: (acc[k]['opened'], k)): out.setdefault((acc[k]['customer'], acc[k]['product']), k)
    return out
def month_items(month, base, acc, cust, gone, loans, seed):
    """All movements of the month in the order they are planned; base holds the balances at its beginning, loans what each borrower must pay."""
    y, m = map(int, month.split('-')); r = random.Random(f'{seed}/{month}/movements')
    days = [d for d in (dt.date(y, m, 1) + dt.timedelta(i) for i in range(31)) if d.month == m and business_day(d)]; nr = [d.day for d in days]
    on = lambda n: days[min(bisect.bisect_left(nr, n), len(days) - 1)]                       # that day or the next business day
    upto = lambda n: days[max(bisect.bisect_right(nr, n) - 1, 0)]                             # that day or the last business day before it
    some = lambda: days[int(r.random() * len(days))]
    live = [k for k in base if k in acc and k not in gone and acc[k]['product'] in ('GP', 'GB')]
    H = {k: habits(k, acc[k], cust[acc[k]['customer']], seed) for k in live}
    payer = paying_accounts(live, acc); pays = lambda k: month < '1975-08' or payer[acc[k]['customer'], acc[k]['product']] == k      # until July 1975 every current account of a borrower was charged: a mistake, paid back in August (refunds.csv)
    used_to = {x['account']: int(x['closing_pf']) for x in read(BANK / 'months/1973-12.csv')} or base      # what each customer usually keeps
    raise_ = WAGES[y] / WAGES[1974]; prices = raise_
    firms = [k for k in live if acc[k]['product'] == 'GB']; people = [k for k in live if acc[k]['product'] == 'GP']
    shops = [k for k in firms if H[k]['trade'] in SHOPS]; out = []; add = lambda *x: out.append(Item(*x))
    def picker(ks):
        w, s = [], 0
        for k in ks: s += H[k]['sales']; w.append(s)
        return lambda q: ks[min(bisect.bisect_left(w, q * s), len(ks) - 1)]
    some_firm, some_shop = picker(firms), picker(shops)
    makers = [k for k in firms if TRADE[H[k]['trade']][0] < .2]; supplier = picker(makers); AMONG = .22      # share of goods bought from another customer of ours
    from_firms = AMONG * sum(H[k]['sales'] * TRADE[H[k]['trade']][3] for k in firms) / sum(H[k]['sales'] for k in makers)
    def employer(k):                                    # half of the employers bank with us; a firm keeps its people unless it leaves
        q = random.Random(f'{seed}/{k}/employer'); return some_firm(q.random()) if q.random() < .5 else ''
    staff, till, bills = collections.Counter(), collections.Counter(), collections.Counter()
    for k in people:
        h = H[k]; wage = round(h['wage'] * raise_ * (1.35 if m == 11 and h['work'] == 'wage' else 1)) * DM; b = base[k]; free = b
        boss = employer(k) if h['work'] == 'wage' else ''
        if h['work'] == 'pension': add(upto(31), '', k, wage, 'RENTE'); income = wage
        elif h['work'] == 'wage':
            parts = [(15, .4), (31, .6)] if h['payday'] == 'both' else [(h['payday'], 1)]; income = 0
            for d, part in parts:
                v = round(wage * part); add(upto(d), boss, k, v, 'LOHN', True); staff[boss] += v if boss else 0; income += v
        else:
            income = 0
            for _ in range(r.choice((0, 1, 1, 2))):
                v = round(h['wage'] * raise_ * r.uniform(.3, .9)) * DM; add(some(), '', k, v, r.choice(('EINZAHLUNG', 'GUTSCHRIFT'))); income += v
        fixed = 0
        if h['rent']: v = round(h['rent'] * prices) * DM; add(on(1), k, '', v, h['rentby']); fixed += v
        if h['work'] != 'youth' and m % 2 == h['turn'] % 2: v = round(r.uniform(45, 140) * prices * 100); add(on(12 + h['turn'] * 3), k, '', v, 'LASTSCHRIFT' if h['debit'] else 'UEBERWEISUNG'); fixed += v
        if h['phone']: v = round(r.uniform(22, 70) * 100); add(on(20), k, '', v, 'LASTSCHRIFT'); fixed += v
        if h['work'] in ('wage', 'pension') and m % 3 == h['turn']: v = round(h['wage'] * r.uniform(.03, .08) * 100); add(on(5), k, '', v, 'LASTSCHRIFT' if h['debit'] else 'UEBERWEISUNG'); fixed += v
        for loan, v in loans.get(acc[k]['customer'], {}).items():
            if loan[2:4] != 'BL' and pays(k): add(on(1), k, '', v, 'RATE', True); fixed += v
        # the rest is spent; who has more than usual spends more, who has less saves
        aim = h['keep'] * h['wage'] * raise_ * DM; aim = .8 * used_to[k] + .2 * aim if k in used_to else aim; spend = max(0, (income - fixed) * MOOD[m - 1] * r.uniform(.9, 1.1) + .35 * (b - aim)); spend = min(spend, max(0, b + income - fixed + int(acc[k]['limit_pf']) * .6))
        checks = r.choice((0, 1, 2, 3, 5)) if h['card'] else 0; near = [on(1), on(2), upto(15), on(16), upto(31)]
        for _ in range(checks):
            v = min(GUARANTEE, round(r.lognormvariate(math.log(95), .7) * prices * 100), round(spend * .5))
            if v < 500: break
            spend -= v; shop = some_shop(r.random()) if r.random() < .6 else ''; till[shop] += v; add(some(), k, shop, v, 'EC-SCHECK', True)
        if r.random() < .22 and spend > 20000: v = round(min(spend * .5, r.lognormvariate(math.log(180), .8) * 100)); spend -= v; f = some_firm(r.random()) if r.random() < .5 else ''; bills[f] += v; add(some(), k, f, v, 'V-SCHECK')
        for _ in range(r.choice((0, 0, 1, 1, 2, 3)) if h['work'] != 'youth' else 0):
            v = round(min(spend * .3, r.lognormvariate(math.log(85), .8) * prices * 100))
            if v < 500: break
            spend -= v; f = some_firm(r.random()) if r.random() < .45 else ''; bills[f] += v; add(some(), k, f, v, 'UEBERWEISUNG')
        if m in (6, 7, 8) and r.random() < .12 and spend > 30000: v = round(min(spend * .5, r.lognormvariate(math.log(350), .5) * 100)); spend -= v; add(some(), k, '', v, 'REISEZAHLUNG')
        n = h['cash'] if h['work'] != 'youth' else 1; been = set()
        for i in range(n):
            v = round(spend / n * r.uniform(.6, 1.4) / 1000) * 1000
            if v < 1000: continue
            day = r.choice(near) if r.random() < .6 else some()
            for _ in range(9 if month >= '1974-02' else 0):     # January 1974 is closed with several withdrawals on one day
                if day not in been: break
                day = some()
            been.add(day); add(day, k, '', v, 'AUSZAHLUNG')
    weekdays = {d: 1.6 if d.weekday() == 0 else 1.3 if d.weekday() == 4 else .8 for d in days}
    for k in firms:
        h = H[k]; t = TRADE[h['trade']]; season = int(t[4].split()[m - 1]) / 100; sales = h['sales'] * season * prices * r.uniform(.92, 1.08) * DM; b = base[k]
        cash, bycheck = sales * t[0], sales * t[1]; rest = max(0, sales - cash - bycheck - bills[k] - (from_firms * sales if t[0] < .2 else 0)); bycheck = max(0, bycheck - till[k]); n = max(4, 60 * h['size'])
        if cash > 5000:                                 # the till is paid in at the counter or through the night safe
            ds = days if h['trade'] in DAILY and h['size'] > .5 else days[::2] if h['trade'] in DAILY else days[r.randrange(3)::5]; w = [weekdays[d] * r.uniform(.8, 1.2) for d in ds]
            for d, x in zip(ds, w): add(d, '', k, max(500, round(cash * x / sum(w) / 500) * 500), 'EINZAHLUNG')
        far = min(rest, sales * ABROAD[h['trade']][0]) if h['abroad'] else 0; rest -= far
        for part, share, kind in ((far, .04, 'AUSLAND EINGANG'), (bycheck, .10, 'SCHECKEINREICHUNG'), (rest, .30, 'GUTSCHRIFT')):
            c = max(1, round(n * share * (part > 0))) if part > 3000 else 0; w = [r.lognormvariate(0, .8) for _ in range(c)]
            for x in w: add(some(), '', k, max(100, round(part * x / sum(w))), kind)
        # what goes out: wages to other banks, health insurance, taxes, goods, rent, loan, the owner
        pay = max(0, sales / season * t[2] * .62 - staff[k]); spent = staff[k]
        if pay > 20000: add(upto(h['payday']), k, '', round(pay), 'LOHN SAMMEL', True); spent += round(pay)
        for d, share, kind in ((10, .022 + t[2] * .10, 'FINANZAMT'), (15, t[2] * .22, 'KRANKENKASSE')): v = round(sales / season * share); add(on(d), k, '', v, kind); spent += v
        if h['rent']: v = round(h['sales'] * .035 / 10) * 1000; add(on(1), k, '', v, 'DAUERAUFTRAG'); spent += v
        for loan, v in loans.get(acc[k]['customer'], {}).items():
            if loan[2:4] == 'BL' and pays(k): add(on(1), k, '', v, 'RATE', True); spent += v
        v = round(h['sales'] * h['own'] / 50) * 5000; spent += v
        for d in (on(3), on(17)): add(d, k, '', v // 2, 'BARSCHECK')
        aim = used_to.get(k, h['aim']); goods = max(sales * t[3] * .4, sales - spent + .25 * (b - aim)); goods = min(goods, max(0, b + sales - spent + int(acc[k]['limit_pf']) * (.97 if month >= '1974-05' else .7)))     # .7 until April 1974 was a mistake: it pushed firms out of their overdrafts
        far = goods * ABROAD[h['trade']][1] / t[3] * .7 if h['abroad'] else 0; goods -= far; c = max(1, round(n * .03)) if far > 50000 else 0; w = [r.lognormvariate(0, .6) for _ in range(c)]
        for x in w: add(some(), k, '', round(far * x / sum(w)), 'AUSLAND ZAHLUNG')
        c = max(1, round(n * .42)); w = [r.lognormvariate(0, .9) for _ in range(c)]
        for x in w:
            v = round(goods * x / sum(w))
            if v < 100: continue
            q = r.random(); f = supplier(r.random()) if r.random() < AMONG else ''; add(some(), k, f if f != k else '', v, 'V-SCHECK' if q < .3 else 'LASTSCHRIFT' if q < .4 else 'UEBERWEISUNG')
    if month >= '1975-08':
        for x in read(BANK / 'refunds.csv'):
            if x['month'] == month and x['account'] in H: add(on(18), '', x['account'], int(x['amount_pf']) + int(x['interest_pf']), 'GUTSCHRIFT')
    return out, H

RANK = {'LOHN': 0, 'RENTE': 0, 'AUSLAND EINGANG': 1, 'GUTSCHRIFT': 1, 'EINZAHLUNG': 1, 'SCHECKEINREICHUNG': 1}
def settle_machine(items, base, acc):
    """From 1 April 1975, the rule of the machine (system/giro/giroteil, girodisp), so that paper and machine can be compared: every evening first the money from
    outside, then what must be paid, then the rest in the order of the vouchers, standing orders last. Money from another customer counts for the cover from the next day on."""
    bal, posts, back = dict(base), [], []; limit = {k: int(acc[k]['limit_pf']) for k in base if k in acc}; days = collections.defaultdict(list)
    for i in items:
        if i.pf > 0 and (i.debit or i.credit): days[i.day].append(i)
    for day in sorted(days):
        late = []; today = days[day]
        def give(i): bal[i.credit] += i.pf; posts.append((day, i.credit, i.pf, 0, CREDIT_KIND.get(i.kind, i.kind)))
        for i in today:
            if not i.debit: give(i)
        for part in ([i for i in today if i.debit and i.must], [i for i in today if i.debit and not i.must and i.kind != 'DAUERAUFTRAG'], [i for i in today if i.debit and not i.must and i.kind == 'DAUERAUFTRAG']):
            for i in part:
                if not i.must and bal[i.debit] - i.pf < -limit[i.debit]: back.append(i); continue
                bal[i.debit] -= i.pf; posts.append((day, i.debit, 0, i.pf, i.kind))
                if i.credit: late.append(i)
        for i in late: give(i)
    return posts, back, bal
BLOCKS, CARRY = BANK / 'blocks.csv', BANK / 'carried.csv'
BHEAD = ['account', 'kind', 'from_no', 'to_no', 'from', 'until', 'reason', 'entered', 'released']; CHEAD = ['month', 'account', 'credit', 'pf', 'kind', 'no', 'free']
CHECKS = 'EC-SCHECK', 'V-SCHECK', 'BARSCHECK'
OWN_CLAIM = 'RATE', 'RUECKSCHECK', 'GEBUEHR'             # what the bank itself is owed goes through a block (assumed)
def check_numbers(month, items, seed):
    """Every account uses its forms one after the other; a new book of forms each month (assumed)."""
    n = collections.Counter(); at = (int(month[:4]) - 1976) * 12 + int(month[5:]) - 1; first = {}
    for i in sorted((i for i in items if i.kind in CHECKS and i.debit and i.pf > 0), key=lambda i: i.day):
        if i.debit not in first: first[i.debit] = random.Random(f'{seed}/{i.debit}/check').randrange(10000, 90000) * 1000
        i.no = f'{(first[i.debit] + at * 1000 + n[i.debit]) % 10**8:08d}'; n[i.debit] += 1
    return first, at
def new_blocks(month, items, keep, acc, cust, seed, first, at):
    """Stopped checks (S), accounts without debits (D) and accounts blocked altogether (K) entered in this month. All numbers are assumptions."""
    r = random.Random(f'{seed}/{month}/blocks'); y, m = map(int, month.split('-')); days = sorted({i.day for i in items}); out = []; start = month == '1976-04'
    never = {t['account'] for f in (BANK / 'counter').glob('*.csv') for t in read(f)}; ks = sorted(k for k in keep if k not in never); people = [k for k in ks if acc[k]['product'] == 'GP']; firms = [k for k in ks if acc[k]['product'] == 'GB' and -int(acc[k]['limit_pf']) <= keep[k] < 20000 * DM]
    pay, lend = (103, 233), (116, 117)
    def add(k, kind, lo, hi, d, until, why): e, f = pay if kind == 'S' else lend; out.append(dict(zip(BHEAD, (k, kind, lo, hi, d, until, why, e, f))))
    half = lambda d: d + dt.timedelta(183)
    checks = sorted((i for i in items if i.no and i.debit not in never), key=lambda i: (i.day, i.no)); by = lambda kind: [i for i in checks if i.kind == kind]
    for i in r.sample(by('V-SCHECK'), 7): add(i.debit, 'S', i.no, i.no, max(days[0], i.day - dt.timedelta(r.choice((0, 0, 1, 2)))), half(i.day), 'Auftrag des Kunden')
    for i in r.sample(by('EC-SCHECK'), 4): add(i.debit, 'S', i.no, f'{int(i.no) + 9:08d}', i.day, half(i.day), r.choice(('Verlust', 'Diebstahl')))
    for _ in range(80 if start else 18):                 # stopped, but nobody presents them
        k = r.choice(ks); no = f"{(first.get(k, r.randrange(10000, 90000) * 1000) + at * 1000 + 900 + r.randrange(90)) % 10**8:08d}"; d = r.choice(days); add(k, 'S', no, no, days[0] if start else d, half(d), 'Auftrag des Kunden')
    old = [k for k in people if '1880' < (cust[acc[k]['customer']]['born'] or '1950')[:4] < '1916']
    for pool, n, why, lo, hi in ((people + firms * 4, (30, 9), 'Pfändung', 25, 100), (old, (35, 14), 'Todesfall', 30, 75), (people, (3, 2), 'Verlust der Karte', 5, 14)):
        for k in r.sample(pool, n[0] if start else n[1]): d = days[0] if start and r.random() < .7 else r.choice(days); add(k, 'D', '', '', d, d + dt.timedelta(r.randint(lo, hi)), why)
    for k in r.sample(firms, 5 if start else 1): add(k, 'K', '', '', days[0] if start else r.choice(days), '1978-12-31', 'Konkurs')
    seen = {(x['account']) for x in read(BLOCKS) if x['kind'] in 'DK'}; good = []
    for x in out:
        if x['kind'] in 'DK':
            if x['account'] in seen: continue
            seen.add(x['account'])
        good.append({k: str(v) for k, v in x.items()})
    return good
def settle_blocks(month, items, base, acc, cust, seed, store=False):
    """From April 1976 (decisions 64 and 70), the rule of settle_machine and: stopped checks, blocked accounts, what the branches decide in the morning on the unpaid items, returned checks and their
    fee. Adds the new movements to items. store: month.py keeps the new blocks and what the last evening leaves for the first one of the next month."""
    r = random.Random(f'{seed}/{month}/decisions'); first, at = check_numbers(month, items, seed); old = read(BLOCKS); at_day = sorted({i.day for i in items if i.pf > 0}); after = dict(zip(at_day, at_day[1:]))
    if not any(x['from'][:7] == month for x in old):
        fresh = new_blocks(month, items, base, acc, cust, seed, first, at); old += fresh
        if store: append(BLOCKS, BHEAD, fresh)
    for i in items: i.free = i.kind in OWN_CLAIM
    items += [Item(at_day[0], x['account'], x['credit'] if x['credit'] in base else '', int(x['pf']), x['kind'], True, x['no'], x['free'] == 'J', True) for x in read(CARRY) if x['month'] == month and x['account'] in base]
    bal, posts, back = dict(base), [], []; limit = {k: int(acc[k]['limit_pf']) for k in base if k in acc}; days = collections.defaultdict(list); left = []; counts = {}
    for i in items:
        if i.pf > 0 and (i.debit or i.credit): days[i.day].append(i)
    def later(d, i):
        i.day = d; items.append(i)
        days[d].append(i) if d else left.append(i)
    for i in [i for i in items if i.kind == 'SCHECKEINREICHUNG' and not i.debit and i.pf > 0]:              # a check on another bank comes back after two business days
        if r.random() < .012: d = after.get(after.get(i.day)) if i.day in after else None; later(d, Item(None, i.credit, '', min(i.pf, round(r.lognormvariate(math.log(260), .8) * DM)), 'RUECKSCHECK', True, '', True, True))
    for day in at_day:
        late = []; today = days[day]; on = [x for x in old if x['from'] <= str(day) < x['until']]; stop = collections.defaultdict(list); refused = []; count = counts[day] = collections.Counter()
        for x in on: x['kind'] == 'S' and stop[x['account']].append((x['from_no'], x['to_no']))
        full = {x['account'] for x in on if x['kind'] == 'K'}; out_ = {x['account'] for x in on if x['kind'] == 'D'}
        def why(i):
            if i.free: return ''
            if (i.debit or i.credit) in full or (i.debit in out_ and not (i.kind == 'EC-SCHECK' and i.must)): return 'S'
            if i.debit and i.credit in full: return 'E'
            return 'V' if i.no and any(a <= i.no <= b for a, b in stop.get(i.debit, ())) else ''
        def give(i): bal[i.credit] += i.pf; posts.append((day, i.credit, i.pf, 0, CREDIT_KIND.get(i.kind, i.kind)))
        def no(i, w): back.append(i); refused.append((i, w)); count[w] += 1
        # Where the counter has a screen, cash is decided on the spot: balance of the morning and what was paid in and out since. What is refused never reaches the evening
        cash = collections.Counter()
        for i in today:
            k = i.debit or i.credit
            if i.kind not in AT_THE_DESK or i.late or i.must or str(day) < COUNTERS.get(acc[k]['office'], '9999'): continue
            i.desk = why(i) or ('D' if i.debit and bal[k] + cash[k] - i.pf < -limit[k] else 'J')
            if i.desk == 'J': i.must = i.free = True; cash[k] += -i.pf if i.debit else i.pf
        today = [i for i in today if i.desk in ('', 'J')]
        for i in today:
            if not i.debit: no(i, 'S') if why(i) else give(i)
        for part in ([i for i in today if i.debit and i.must], [i for i in today if i.debit and not i.must and i.kind != 'DAUERAUFTRAG'], [i for i in today if i.debit and not i.must and i.kind == 'DAUERAUFTRAG']):
            for i in part:
                w = why(i) or ('D' if not i.must and bal[i.debit] - i.pf < -limit[i.debit] else '')
                if w: no(i, w); continue
                bal[i.debit] -= i.pf; posts.append((day, i.debit, 0, i.pf, i.kind)); count['fee'] += i.kind == 'GEBUEHR'; count['return'] += i.kind == 'RUECKSCHECK'; count['late'] += i.late and i.kind not in OWN_CLAIM
                if i.credit: late.append(i)
        for i in late: give(i)
        # the morning list: the branch, Lending or its head decides (shares assumed); silence means no
        stand = {}; tomorrow = after.get(day)
        for i, w in refused:
            if i.late or not i.debit or i.kind in ('AUSZAHLUNG', 'BARSCHECK'): continue
            k = i.debit; again = lambda free: later(tomorrow, Item(None, k, i.credit, i.pf, i.kind, True, i.no, free, True))
            if w == 'D':
                stand[k] = stand.get(k, bal[k]) - i.pf; over = -stand[k] - limit[k]; q = r.random()
                if over <= 0 or q < (.3 if over <= 500 * DM else .12 if over <= 5000 * DM else .06): again(False); count['paid'] += 1
                elif i.kind == 'V-SCHECK': later(tomorrow, Item(None, k, '', 500, 'GEBUEHR', True, '', True, True))
            elif w == 'V' and i.kind == 'EC-SCHECK' and r.random() < .6 or w == 'S' and k in out_ and r.random() < .1: again(True); count['paid'] += 1
    for i in left: items.remove(i)
    if store: append(CARRY, CHEAD, [dict(zip(CHEAD, (str(next_business_day(at_day[-1]))[:7], i.debit, i.credit, i.pf, i.kind, i.no, 'J' if i.free else 'N'))) for i in left])
    settle_blocks.counts, settle_blocks.rows = counts, old
    return posts, back, bal
CREDIT_KIND = {'EC-SCHECK': 'SCHECKEINREICHUNG', 'V-SCHECK': 'SCHECKEINREICHUNG', 'UEBERWEISUNG': 'GUTSCHRIFT', 'LASTSCHRIFT': 'GUTSCHRIFT'}
def settle(items, base, acc):
    """Post day by day. What an account cannot pay goes back to where it came from; guaranteed checks and wages are paid all the same.
    Returns the postings (day, account, credit, debit, kind) and what was sent back."""
    bal, posts, back = dict(base), [], []; final = max(i.day for i in items)
    limit = {k: int(acc[k]['limit_pf']) for k in base if k in acc}
    for i in sorted(items, key=lambda i: (i.day, RANK.get(i.kind, 2))):
        if i.pf <= 0: continue
        d, c = i.debit, i.credit
        if d and not i.must and bal[d] - i.pf < -limit[d]:
            back.append(i)
            if i.kind == 'V-SCHECK' and c:              # credited subject to payment, taken back three days later
                posts += [(i.day, c, i.pf, 0, 'SCHECKEINREICHUNG'), (min(next_business_day(i.day + dt.timedelta(2)), final), c, 0, i.pf, 'RUECKSCHECK')]
            continue
        if d: bal[d] -= i.pf; posts.append((i.day, d, 0, i.pf, i.kind))
        if c: bal[c] += i.pf; posts.append((i.day, c, i.pf, 0, {'EC-SCHECK': 'SCHECKEINREICHUNG', 'V-SCHECK': 'SCHECKEINREICHUNG', 'UEBERWEISUNG': 'GUTSCHRIFT', 'LASTSCHRIFT': 'GUTSCHRIFT'}.get(i.kind, i.kind)))
    return posts, back, bal

def current_accounts(month, base, acc, cust, gone, loans, seed, store=False):
    items, H = month_items(month, base, acc, cust, gone, loans, seed)
    keep = {k: v for k, v in base.items() if k in acc and acc[k]['product'] in ('GP', 'GB') and k not in gone}
    if month >= '1976-04': return (*settle_blocks(month, items, keep, acc, cust, seed, store), H)
    return (*(settle_machine if month >= '1975-04' else settle)(items, keep, acc), H)

if __name__ == '__main__':
    month = sys.argv[1]; acc, cust, gone = accounts(), customers(), closed(); base = balances(); loans = collections.defaultdict(dict)
    part = {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}
    for k, a in acc.items():
        if a['product'] in part and k not in gone and base[k] < 0: loans[a['customer']][k] = min(-base[k], round(int(a['original_pf']) * part[a['product']] / 100) * 100)
    runs = [month] if len(sys.argv) < 3 or sys.argv[2] != 'year' else [f'{month[:4]}-{i:02d}' for i in range(1, 13)]
    for month in runs:
        posts, back, bal, H = current_accounts(month, base, acc, cust, gone, loans, clock()['seed'])
        if len(sys.argv) > 2 and sys.argv[2] in acc:
            k = sys.argv[2]; b = base[k]; print(cust[acc[k]['customer']]['name'], H[k]); print(f"{'':10} {'ALTER SALDO':20}{'':12}{dm(b):>14}")
            for d, a, cr, db, kind in sorted((p for p in posts if p[1] == k), key=lambda p: p[0]): b += cr - db; print(f'{d:%d.%m.%Y} {kind:20}{dm(cr - db):>12}{dm(b):>14}')
            break
        for p in ('GP', 'GB'):
            mine = [x for x in posts if acc[x[1]]['product'] == p]; ks = [k for k in bal if acc[k]['product'] == p]
            print(month, p, len(ks), 'accounts', len(mine), 'postings', 'in', dm(sum(x[2] for x in mine)), 'out', dm(sum(x[3] for x in mine)), 'balance', dm(sum(base[k] for k in ks)), '->', dm(sum(bal[k] for k in ks)), 'overdrawn', sum(bal[k] < 0 for k in ks), dm(sum(min(0, bal[k]) for k in ks)))
        if len(runs) == 1:
            print(collections.Counter(x[4] for x in posts).most_common()); print('sent back', collections.Counter(i.kind for i in back)); d = collections.Counter(str(x[0]) for x in posts); print('busiest', d.most_common(3), 'quietest', d.most_common()[-2:])
        base.update(bal)
