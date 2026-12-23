#!/usr/bin/env python3
"""Close one paper month. Usage: month.py YYYY-MM

Generates movements for every account, adds what happened at the counter, opens
and closes accounts, draws random events and moves the clock to the next business day.
A closed month cannot be run again.
"""
import collections, csv, datetime as dt, json, math, random, sys
import genesis
from books import *
import movements
from movements import current_accounts
EVENTS = [('posting_machine_failure', .30), ('operations_resignation', .25), ('influenza', .40), ('month_end_difference', .35),
          ('customer_complaint_to_board', .30), ('article_in_local_paper', .15), ('business_customer_leaves', .10),
          ('double_credit_across_former_banks', .10), ('robbery', .01)]
# monthly openings: number, median amount in DM (loans: paid out; others: first deposit), spread
OPEN = {'GP': (150, 600, .8), 'GB': (18, 5000, 1), 'SP': (210, 700, 1.1), 'TD': (45, 33000, .9), 'PL': (340, 5000, .5), 'BL': (15, 150000, .9), 'ML': (11, 40000, .5)}
if len(sys.argv) > 1 and sys.argv[1] >= '1974-04': OPEN.update(PL=(440, 5000, .5), BL=(20, 150000, .9))     # decided on 29 March 1974: quicker answers and half a percent less for new business loans (effect assumed)
CLOSE = {'GP': 60, 'GB': 9, 'SP': 110, 'TD': 38}
# Herstatt of Cologne was closed on 26 June 1974; for a while people take money out of private banks (size of the effect assumed)
if len(sys.argv) > 1 and sys.argv[1] == '1974-06': CLOSE.update(TD=52)
if len(sys.argv) > 1 and sys.argv[1] == '1974-07': CLOSE.update(TD=105, SP=240); OPEN.update(TD=(22, 33000, .9), SP=(150, 700, 1.1))
if len(sys.argv) > 1 and sys.argv[1] == '1974-08': CLOSE.update(TD=60, SP=150); OPEN.update(TD=(34, 33000, .9), SP=(190, 700, 1.1))
LOANS = ('PL', 'BL', 'ML')
# quarterly closing of current accounts; all rates are assumptions to be sourced
DEBIT_RATE, CREDIT_RATE = (.11 if len(sys.argv) > 1 and sys.argv[1] >= '1973-10' else .10), .005            # yearly, on the average of the month-end balances
if len(sys.argv) > 1 and sys.argv[1] >= '1975-04': DEBIT_RATE = .105            # decided on 28 February 1975
if len(sys.argv) > 1 and sys.argv[1] >= '1975-10': DEBIT_RATE = .10             # decided on 29 August 1975
BASE_FEE = {'GP': 3 * DM, 'GB': 12 * DM}       # DM per quarter
ITEM_FEE = {'GP': 0, 'GB': 30}                 # pfennigs per posting

def quarter(month, rows, acc):
    """Charge interest and fees for the quarter ending with this month."""
    y, m = map(int, month.split('-'))
    hist = {}
    for f in [BANK / f'months/{y}-{i:02d}.csv' for i in (m - 2, m - 1)]:
        for x in read(f): hist.setdefault(x['account'], []).append((int(x['closing_pf']), int(x['credits']) + int(x['debits'])))
    out = []
    for x in rows:
        p = acc[x[0]]['product']
        if p not in BASE_FEE: continue
        h = hist.get(x[0], []) + [(x[5], x[1] + x[3])]
        part = len(h) / 12
        owed = round(sum(-min(b, 0) for b, _ in h) / len(h) * DEBIT_RATE * part)
        paid = round(sum(max(b, 0) for b, _ in h) / len(h) * CREDIT_RATE * part)
        fee = BASE_FEE[p] + ITEM_FEE[p] * sum(n for _, n in h)
        x[1] += paid > 0; x[2] += paid; x[3] += 1; x[4] += owed + fee; x[5] += paid - owed - fee
        out.append((x[0], paid, owed, fee, x[5]))
    (BANK / 'closings').mkdir(exist_ok=True)
    with open(BANK / f'closings/{y}-Q{m // 3}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['account', 'interest_paid_pf', 'interest_charged_pf', 'fees_pf', 'new_balance_pf']); w.writerows(out)
    print('quarter closed:', len(out), 'accounts; paid', dm(sum(o[1] for o in out)), 'charged', dm(sum(o[2] for o in out)), 'fees', dm(sum(o[3] for o in out)))

SAVINGS = {1973: ({'E': .045, 'G': .045, 'R': .0425}, .055), 1974: ({'E': .055, 'G': .055, 'R': .055}, .055)}    # rate of the year, rate since October

def savings_interest(year, rows, acc):
    """Credit the year's interest on savings, by hand as in the paper bank: the usual calculation on the balances of the months, and since October
    1973 a quarter of the difference in the rate on the lowest balance since then. Dates within a month are not known here, so a month
    counts with the average of its first and last balance."""
    usual, late = SAVINGS[year]; hist = {}
    for m in range(1, 12):
        for x in read(BANK / f'months/{year}-{m:02d}.csv'):
            if acc[x['account']]['product'] == 'SP': hist.setdefault(x['account'], {})[m] = int(x['closing_pf'])
    first = {k: int(a['balance_pf']) for k, a in acc.items()}
    if year > 1973: first.update({x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{year - 1}-12.csv')})
    out = []
    for x in rows:
        k = x[0]
        if acc[k]['product'] != 'SP': continue
        h = dict(hist.get(k, {})); h[12] = x[5]; h[0] = first[k] if acc[k]['opened'][:4] < str(year) else 0
        base = usual[acc[k]['bank']]; z = sum((h.get(m - 1, 0) + h.get(m, 0)) / 2 for m in range(1, 13)) / 12 * base
        z = max(0, round(z + min(h.get(m, 0) for m in (9, 10, 11, 12)) * (late - base) / 4))
        if z: x[1] += 1; x[2] += z; x[5] += z
        out.append((k, z, x[5]))
    (BANK / 'closings').mkdir(exist_ok=True)
    with open(BANK / f'closings/{year}-savings.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['account', 'interest_pf', 'new_balance_pf']); w.writerows(out)
    print('savings interest:', len(out), 'accounts', dm(sum(o[1] for o in out)))

def machine_interest(month, target):
    """The year's interest as the machine must work it out: day by day from the single postings. Added to the closed month."""
    sys.path.insert(0, str(ROOT / 'system/savings')); from interest_check import interest; from daily import month_postings
    due = interest(month); month_postings.cache_clear(); rows = list(csv.reader(open(target, encoding='utf-8'))); out = []
    for x in rows[1:]:
        if x[0] not in due: continue
        b, z, _ = due[x[0]]; assert b == int(x[5]), x
        if z: x[1], x[2], x[5] = int(x[1]) + 1, int(x[2]) + z, b + z
        out.append((x[0], z, x[5]))
    with open(target, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    with open(BANK / f'closings/{month[:4]}-savings.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['account', 'interest_pf', 'new_balance_pf']); w.writerows(out)
    print('savings interest:', len(out), 'accounts', dm(sum(o[1] for o in out)))

def machine_quarter(month, rows, last, new, shut):
    """The quarterly closing from June 1975, as the machine works it out (system/giro/giroabsl): interest day by day, for every account open on the last evening."""
    sys.path.insert(0, str(ROOT / 'system/giro')); from figures import quarter_figures
    acc = accounts(); f = quarter_figures(month, last, {x[0]: x[5] for x in rows if x[0] in new and acc[x[0]]['product'] in BASE_FEE}); half = lambda n, d: (2 * n + d) // (2 * d); out = []
    for x in rows:
        if x[0] not in f or x[0] in shut: continue
        b, plus, minus, n = f[x[0]]; p = acc[x[0]]['product']; assert b == x[5], (x, b)
        paid, owed, fee = half(plus * round(CREDIT_RATE * 10000), 3600000), half(minus * round(DEBIT_RATE * 10000), 3600000), BASE_FEE[p] + ITEM_FEE[p] * n
        x[1] += paid > 0; x[2] += paid; x[3] += 1; x[4] += owed + fee; x[5] += paid - owed - fee; out.append((x[0], paid, owed, fee, x[5]))
    with open(BANK / f'closings/{month[:4]}-Q{int(month[5:]) // 3}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['account', 'interest_paid_pf', 'interest_charged_pf', 'fees_pf', 'new_balance_pf']); w.writerows(out)
    print('quarter closed:', len(out), 'accounts; paid', dm(sum(o[1] for o in out)), 'charged', dm(sum(o[2] for o in out)), 'fees', dm(sum(o[3] for o in out)))

def poisson(r, m):
    if m > 30: return max(0, round(r.gauss(m, math.sqrt(m))))
    l, k, p = math.exp(-m), 0, r.random()
    while p > l: k += 1; p *= r.random()
    return k

def movement(r, p, bal, lim, orig, days):
    """Return credits count, credits, debits count, debits for one account."""
    if p in ('GP', 'GB'):
        if p == 'GP': n, turn = poisson(r, 8 * days / 22), r.lognormvariate(math.log(1000), .4) * DM
        else:
            size = r.lognormvariate(-.3, .77); n, turn = poisson(r, 60 * size * days / 22), 38000 * size * DM
        nc = min(n, max(1, round(n * (.2 if p == 'GP' else .4)))); nd = n - nc
        cr = round(turn) if nc else 0
        db = round(turn * r.uniform(.85, 1.15)) if nd else 0
        db = max(0, min(db, bal + cr + lim))
        return nc, cr, (nd if db else 0), db
    if p == 'SP':
        n = poisson(r, .85 * days / 22); nc = sum(r.random() < .6 for _ in range(n)); nd = n - nc
        cr = sum(round(r.lognormvariate(math.log(150), .7) * DM) for _ in range(nc))
        db = min(bal + cr, sum(round(r.lognormvariate(math.log(210), .7) * DM) for _ in range(nd)))
        return nc, cr, (nd if db else 0), db
    if p == 'TD': return 0, 0, 0, 0
    part = {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}[p]
    cr = min(-bal, round(orig * part / 100) * 100)
    return (1 if cr else 0), cr, 0, 0

def openings(r, month, acc, cust, rows, busy):
    """Append this month's new accounts to rows and return them with new customers."""
    genesis.R = r
    nums, new_acc, new_cust, truth = Numbers(acc, cust), [], [], []
    adult = f'{int(month[:4]) - 21}{month[4:]}'
    folk = {(b, k): [c['customer'] for c in cust.values() if c['bank'] == b and c['kind'] == k] for b in 'EGR' for k in 'PF'}
    grown = {k: [c for c in v if cust[c]['born'] and cust[c]['born'] < adult] if k[1] == 'P' else v for k, v in folk.items()}
    for prod, (n, median, sigma) in OPEN.items():
        for _ in range(n):
            b = r.choices('EGR', genesis.COUNT[prod])[0]
            kind = 'F' if prod in ('GB', 'BL') else r.choice('PF') if prod == 'TD' else 'P'
            office = f"{b}{r.randint(1, len(genesis.OFFICES[b]))}"
            if prod == 'GB' or prod in ('GP', 'SP') and r.random() < .5:
                p = (genesis.firm if kind == 'F' else genesis.person)(b)
                c = nums.customer(b)
                new_cust.append(dict(zip(CUST, (c, b, kind, p['name'], p['born'], p['street'], p['town']))))
                truth.append({'customer': c, 'true_identity': f'N{c}'})
            else: c = r.choice((folk if prod in ('GP', 'SP') else grown)[b, kind])
            born = p['born'] if c not in cust else cust[c]['born']
            minor = prod == 'GP' and not (born and born < adult)
            pf = max(100, round(r.lognormvariate(math.log(median), sigma)) * DM)
            number = nums.account(b, prod, office)
            loan = prod in LOANS
            a = dict(zip(ACC, (f'{b}-{prod}-{number}', b, prod, number, c, office, f'{month}-{r.randint(1, 28):02d}', 0,
                               0 if minor else r.choice([0, 500, 1000]) * DM if prod == 'GP' else r.choice([0, 5000, 10000]) * DM if prod == 'GB' else 0, pf if loan else 0)))
            new_acc.append(a)
            rows.append([a['account']] + ([0, 0, 1, pf, -pf] if loan else [1, pf, 0, 0, pf]))
    return new_acc, new_cust, truth

def main():
    month = sys.argv[1]
    y, m = map(int, month.split('-'))
    first = dt.date(y, m, 1)
    last = (first + dt.timedelta(31)).replace(day=1) - dt.timedelta(1)
    target = BANK / f'months/{month}.csv'
    if target.exists() or month <= last_closed_month(): sys.exit(f'{month} is already closed')
    if last_closed_month() and (last_closed_month() != str(first - dt.timedelta(1))[:7]): sys.exit(f'{last_closed_month()} is the last closed month; months must follow each other')
    days = sum(business_day(first + dt.timedelta(i)) for i in range(last.day))
    seed = clock()['seed']
    r = random.Random(f'{seed}/{month}')
    acc, cust, gone = accounts(), customers(), closed()
    base = {k: int(a['balance_pf']) for k, a in acc.items()}
    if months(): base.update({x['account']: int(x['closing_pf']) for x in read(months()[-1])})
    desk = {}
    for t in read(BANK / f'counter/{month}.csv'):
        d = desk.setdefault(t['account'], [0, 0, 0, 0]); c, b = int(t['credit_pf']), int(t['debit_pf'])
        d[0] += c > 0; d[1] += c; d[2] += b > 0; d[3] += b
    rows, flow, held = [], {}, set()
    if month >= '1974-01':       # single dated postings on current accounts, see movements.py
        now = {k: base[k] + desk.get(k, (0, 0, 0, 0))[1] - desk.get(k, (0, 0, 0, 0))[3] for k in acc if k not in gone}; loans = {}
        for k, a in acc.items():
            if a['product'] in LOANS and k not in gone: loans.setdefault(a['customer'], {})[k] = movement(r, a['product'], now[k], 0, int(a['original_pf']), days)[1]
        posts, back, after, _ = current_accounts(month, now, acc, cust, gone, loans, seed, True)
        for _, k, c, b, _ in posts: f = flow.setdefault(k, [0, 0, 0, 0]); f[0] += c > 0; f[1] += c; f[2] += b > 0; f[3] += b
        if month >= '1976-04':
            c = sum(movements.settle_blocks.counts.values(), collections.Counter()); held = {x['account'] for x in movements.settle_blocks.rows if x['kind'] in 'DK' and x['until'] > str(last)}
            append(BANK / 'unpaid.csv', ['month', 'no_cover', 'blocked', 'receiver_blocked', 'stopped_checks', 'paid_after_decision', 'returned_checks', 'fees', 'fees_pf'], [dict(month=month, no_cover=c['D'], blocked=c['S'], receiver_blocked=c['E'], stopped_checks=c['V'], paid_after_decision=c['late'], returned_checks=c['return'], fees=c['fee'], fees_pf=500 * c['fee'])]); print('checks and blocks:', dict(c), 'accounts blocked', len(held))
        print('current accounts:', len(posts), 'postings;', len(back), 'items not paid')
    for k, a in acc.items():
        if k in gone: continue
        d = desk.get(k, (0, 0, 0, 0))
        nc, cr, nd, db = flow.get(k, (0, 0, 0, 0)) if month >= '1974-01' and a['product'] in ('GP', 'GB') else movement(r, a['product'], base[k] + d[1] - d[3], int(a['limit_pf']), int(a['original_pf']), days)
        rows.append([k, nc + d[0], cr + d[1], nd + d[2], db + d[3], base[k] + cr + d[1] - db - d[3]])
    if m % 3 == 0 and month < '1975-06': quarter(month, rows, acc)   # before closures and openings
    if m == 12 and y == 1973: savings_interest(y, rows, acc)       # by hand; from 1974 the machine's day-by-day figure, see machine_interest
    shut = []
    if month >= '1973-02':   # January was closed without openings and closures
        o = random.Random(f'{seed}/{month}/openings')
        for prod, n in CLOSE.items():
            pool = [x for x in rows if acc[x[0]]['product'] == prod and x[0] not in desk and x[0] not in held and 0 <= x[5] < (1000 * DM if prod != 'TD' else 10**12)]
            for x in o.sample(pool, n):
                if x[5]: x[3] += 1; x[4] += x[5]; x[5] = 0
                shut.append(x[0])
        shut += [x[0] for x in rows if acc[x[0]]['product'] in LOANS and x[5] == 0]
        new_acc, new_cust, truth = openings(o, month, acc, cust, rows, desk)
        append(BANK / 'new-accounts.csv', ACC, new_acc)
        append(BANK / 'new-customers.csv', CUST, new_cust)
        append(ROOT / 'sim/world/true_identity.csv', ['customer', 'true_identity'], truth)
        append(BANK / 'closures.csv', ['account', 'month'], [{'account': k, 'month': month} for k in shut])
        if m % 3 == 0 and month >= '1975-06': machine_quarter(month, rows, (now, posts, after), {a['account'] for a in new_acc}, set(shut))
        print('opened', len(new_acc), 'closed', len(shut), 'new customers', len(new_cust))
    with open(target, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['account', 'credits', 'credit_pf', 'debits', 'debit_pf', 'closing_pf']); w.writerows(rows)
    er = random.Random(f'{seed}/{month}/events')
    left = {c['no'] for c in read(ROOT / 'sim/people/changes.csv') if c['change'] == 'leaves'}
    drawn = [n for n, p in EVENTS if er.random() < p]
    result = {'month': month, 'working_days': days, 'events': []}
    for n in drawn:
        e = {'event': n, 'day': er.randint(1, 28), 'severity': er.randint(1, 6), 'bank': er.choice('EGR')}
        if n == 'operations_resignation':
            e['staff_no'] = er.choice([s['no'] for s in read(ROOT / 'sim/people/staff.csv') if s['role'] == 'Bookkeeper' and s['no'] not in left])
        result['events'].append(e)
    (ROOT / f'sim/journal/{month}-events.json').write_text(json.dumps(result, indent=1) + '\n')
    set_date(next_business_day(last))
    import renumber; print('new account numbers given', renumber.assign())
    if m == 12 and y > 1973: machine_interest(month, target)
    print(json.dumps(result, indent=1))

if __name__ == '__main__':
    main()
