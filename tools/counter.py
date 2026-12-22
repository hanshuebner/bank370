#!/usr/bin/env python3
"""The bank counter: what a teller can look up and do. See .claude/skills/counter.

Amounts are DM in German notation: 250 or 1.250,50. Accounts are full keys such as
G-SP-24017. Every operation is one voucher; mistakes are reversed, never erased.
"""
import argparse, datetime as dt, fcntl, random, re, sys
from books import *
NOTICE_FREE = 2000 * DM    # savings withdrawable in 30 days without notice (assumption, to be sourced)
MINOR_LIMIT = 300 * DM     # cash out per voucher under 21 without a guardian (assumption)
PHONE_LIMIT = 500 * DM     # cash out on accounts of another former bank (assumption)
KIND = {'cash_in': 'EINZAHLUNG', 'cash_out': 'AUSZAHLUNG', 'cheque_cash': 'SCHECKAUSZAHLUNG', 'cheque_in': 'SCHECKGUTSCHRIFT',
        'transfer_out': 'ÜBERWEISUNG, Belastung', 'transfer_in': 'ÜBERWEISUNG, Gutschrift', 'reversal': 'STORNO'}
TILL = ['date', 'office', 'teller', 'expected_pf', 'counted_pf']
CHEQUE_DAYS = 5            # days until a cheque on another bank counts as paid (assumption)

def die(m): sys.exit('REFUSED: ' + m)
def amount(s):
    if not re.fullmatch(r'(\d{1,3}(\.\d{3})+|\d+)(,\d{2})?', s): die(f'cannot read amount {s!r}; write 250 or 1.250,50')
    pf = round(float(s.replace('.', '').replace(',', '.')) * 100)
    if pf <= 0: die('amount must be positive')
    return pf

class Desk:
    def __init__(self, a):
        self.a, self.acc, self.cust, self.gone, self.bal = a, accounts(), customers(), closed(), balances()
        self.date = clock()['date']
        self.txns = counter_txns()
        if self.date[:7] <= last_closed_month(): die(f'{self.date[:7]} is closed; advance the clock')
        if a.office not in {o['office'] for o in read(BANK / 'offices.csv')}: die(f'unknown office {a.office}')
        self.rows = []
        if a.teller:
            a.teller = self.employee(a.teller, lambda s: s['role'] == 'Teller' and s['office'] == a.office, f'a teller at {a.office}')
            if a.approved: a.approved = self.employee(a.approved, lambda s: s['role'] == 'Office manager' and s['office'] == a.office or s['role'] == 'Acting head', f'the manager of {a.office}')
    def employee(self, who, fits, what):
        left = {c['no'] for c in read(ROOT / 'sim/people/changes.csv') if c['change'] == 'leaves' and c['date'] <= self.date}
        hits = [s for s in read(ROOT / 'sim/people/staff.csv') if s['no'] not in left and fits(s) and who in (s['no'], s['name'], s['name'].split(',')[0])]
        if len(hits) != 1: die(f"{who!r} is {'not' if not hits else 'more than one person who is'} {what}; use the staff number")
        return f"{hits[0]['no']} {hits[0]['name']}"
    def minor(self, c):
        return bool(c['born']) and c['born'] > f'{int(self.date[:4]) - 21}{self.date[4:]}'
    def open_for_business(self):
        t = self.a.time
        if not re.fullmatch(r'\d\d:\d\d', t): die('--time HH:MM is required')
        late = '18:00' if dt.date.fromisoformat(self.date).weekday() == 3 else '16:00'
        if not ('08:30' <= t <= '12:30' or '14:00' <= t <= late): die('the counter is closed at that time')
        if any(x['date'] == self.date and x['teller'] == self.a.teller and x['time'] > t for x in self.txns): die('this teller already has a later voucher today')
        if any(x['date'] == self.date and x['teller'] == self.a.teller for x in read(BANK / 'tills.csv')): die('this till is closed for today')
    def account(self, key):
        if key not in self.acc: die(f'no account {key}')
        if key in self.gone: die(f'{key} is closed')
        a = self.acc[key]
        if a['bank'] != self.a.office[0] and not self.a.phone:
            die(f'{key} is kept by another former bank; its card is not here. Telephone that office, then repeat with --phone')
        return a
    def since(self, key, days, kinds):
        lim = str(dt.date.fromisoformat(self.date) - dt.timedelta(days))
        undone = {t['text'].split()[-1] for t in self.txns if t['kind'] == 'reversal'}
        return [t for t in self.txns if t['account'] == key and t['date'] > lim and t['kind'] in kinds and t['voucher'] not in undone]
    def available(self, key):
        a = self.acc[key]
        waiting = sum(int(t['credit_pf']) for t in self.since(key, CHEQUE_DAYS, ('cheque_in',)))
        return self.bal[key] + int(a['limit_pf']) - waiting, waiting
    def check_debit(self, key, pf, cash):
        a = self.account(key)
        if a['product'] not in ('GP', 'GB', 'SP'): die(f"no withdrawals from {PRODUCT[a['product']]}; refer to an officer")
        if a['product'] == 'SP':
            if pf > self.bal[key] - self.available(key)[1]: die(f'savings balance is only {dm(self.bal[key])} DM (uncleared cheques excluded)')
            used = sum(int(t['debit_pf']) for t in self.since(key, 30, ('cash_out', 'transfer_out')))
            if used + pf > NOTICE_FREE:
                if not self.a.approved: die(f'without notice only {dm(max(0, NOTICE_FREE - used))} DM are free now ({dm(NOTICE_FREE)} in 30 days); more needs approval by the office manager (--approved NAME)')
                self.a.text += ' Vorschusszinsen vormerken'
            self.check_person(a, pf, cash)
            return
        free, waiting = self.available(key)
        if pf > free and not self.a.approved:
            die(f'exceeds available {dm(max(free, 0))} DM (balance {dm(self.bal[key])}, agreed overdraft {dm(int(a["limit_pf"]))}, uncleared cheques {dm(waiting)}); the office manager may approve (--approved NAME)')
        self.check_person(a, pf, cash)
    def check_person(self, a, pf, cash):
        if not cash or self.a.approved: return
        if self.minor(self.cust[a['customer']]) and pf > MINOR_LIMIT: die(f'customer is under 21; more than {dm(MINOR_LIMIT)} DM needs the guardian and the office manager (--approved NAME)')
        if a['bank'] != self.a.office[0] and pf > PHONE_LIMIT: die(f'only {dm(PHONE_LIMIT)} DM may be paid out for another former bank; more needs the office manager (--approved NAME)')
    def post(self, kind, key, cr=0, db=0, cash=0, text=''):
        self.bal[key] += cr - db
        if self.a.approved: text += f' genehmigt: {self.a.approved}'
        self.rows.append(dict(zip(TXN, (0, self.date, self.a.time, self.a.office, self.a.teller, kind, key, cr, db, cash, text.strip()))))
    def commit(self):
        self.open_for_business()
        v = 1 + max((int(t['voucher']) for t in self.txns), default=0)
        for r in self.rows: r['voucher'] = v
        append(BANK / f'counter/{self.date[:7]}.csv', TXN, self.rows)
        for r in self.rows:
            a = self.acc[r['account']]
            print(f"BELEG {v}  {'.'.join(reversed(r['date'].split('-')))} {r['time']}  {KIND[r['kind']]}\n  {r['account']} {PRODUCT[a['product']]}, {self.cust[a['customer']]['name']}"
                  f"\n  {'Gutschrift' if r['credit_pf'] else 'Lastschrift'} {dm(r['credit_pf'] or r['debit_pf'])} DM   neuer Saldo {dm(self.bal[r['account']])} DM\n  {r['text']}")

def c_find(d):
    q = d.a.name.lower()
    if ',' not in q and ' ' in q: q = ', '.join(reversed(q.rsplit(' ', 1)))
    hits = [c for c in d.cust.values() if q in c['name'].lower() and (d.a.phone or c['bank'] == d.a.office[0]) and (not d.a.town or d.a.town.lower() in c['town'].lower()) and (not d.a.born or c['born'] == d.a.born)]
    mine = {}
    for k, a in d.acc.items():
        if k not in d.gone: mine.setdefault(a['customer'], []).append(k)
    for c in hits[:25]: print(c['customer'], c['name'], c['born'] or 'Geburtsdatum fehlt', 'MINDERJÄHRIG' if d.minor(c) else '', c['street'], c['town'], '|', ' '.join(mine.get(c['customer'], ['keine Konten'])))
    print(f'{len(hits)} found' + (', first 25 shown; ask for town, birth date or passbook' if len(hits) > 25 else ''))

def c_card(d):
    k = d.a.account; a = d.account(k); c = d.cust[a['customer']]
    print(f"{k}  {PRODUCT[a['product']]}\n{c['name']}, geb. {c['born'] or '?'}{' MINDERJÄHRIG' if d.minor(c) else ''}, {c['street']}, {c['town']}\neröffnet {a['opened']}, Zweigstelle {a['office']}\nSaldo {dm(d.bal[k])} DM"
          + (f", Kreditlinie {dm(int(a['limit_pf']))} DM, verfügbar {dm(d.available(k)[0])} DM" if a['product'] in ('GP', 'GB') else ''))
    for f in months()[-3:]:
        for x in read(f):
            if x['account'] == k: print(f"  {f.stem}: {x['credits']} Gutschriften {dm(int(x['credit_pf']))}, {x['debits']} Lastschriften {dm(int(x['debit_pf']))}, Endsaldo {dm(int(x['closing_pf']))}")
    for t in d.txns:
        if t['account'] == k: print(f"  Beleg {t['voucher']} {t['date']} {t['kind']} {dm(int(t['credit_pf']) - int(t['debit_pf']))} {t['text']}")

def c_deposit(d):
    a, pf = d.account(d.a.account), amount(d.a.amount)
    if a['product'] == 'TD': die('term deposits are arranged by an adviser')
    if a['product'] in ('PL', 'BL', 'ML') and pf > -d.bal[d.a.account]: die(f'only {dm(-d.bal[d.a.account])} DM is still owed')
    d.post('cash_in', d.a.account, cr=pf, cash=pf, text='Bareinzahlung ' + d.a.text); d.commit()

def c_withdraw(d):
    pf = amount(d.a.amount); d.check_debit(d.a.account, pf, True)
    d.post('cash_out', d.a.account, db=pf, cash=-pf, text='Barauszahlung ' + d.a.text); d.commit()

def c_cheque_cash(d):
    """Pay out a cheque drawn on one of our own accounts."""
    pf = amount(d.a.amount)
    if d.account(d.a.account)['product'] not in ('GP', 'GB'): die('cheques can only be drawn on current accounts')
    if any(t['kind'] in ('cheque_cash',) and t['account'] == d.a.account and f'Scheck {d.a.cheque} ' in t['text'] + ' ' for t in d.since(d.a.account, 10**4, ('cheque_cash',))): die('this cheque has already been paid')
    d.check_debit(d.a.account, pf, True)
    d.post('cheque_cash', d.a.account, db=pf, cash=-pf, text=f'Scheck {d.a.cheque} ' + d.a.text); d.commit()

def c_cheque_in(d):
    """Credit a cheque drawn on another bank, subject to payment."""
    pf = amount(d.a.amount)
    if d.account(d.a.account)['product'] not in ('GP', 'GB', 'SP'): die('credit cheques to a current or savings account')
    d.post('cheque_in', d.a.account, cr=pf, text=f'Scheck {d.a.cheque} auf {d.a.drawn_on}, Eingang vorbehalten ' + d.a.text); d.commit()

def c_transfer(d):
    pf, src = amount(d.a.amount), d.a.account
    d.check_debit(src, pf, False)
    to = d.acc.get(d.a.to)
    if src == d.a.to: die('source and target are the same account')
    if d.acc[src]['product'] == 'SP' and not (to and to['customer'] == d.acc[src]['customer']): die('savings can only be transferred to the same customer\'s own account')
    if to:
        if d.a.to in d.gone: die(f'{d.a.to} is closed')
        if to['product'] == 'TD': die('term deposits are arranged by an adviser')
        if to['product'] in ('PL', 'BL', 'ML') and pf > -d.bal[d.a.to]: die(f'only {dm(-d.bal[d.a.to])} DM is still owed')
    elif re.match(r'[EGR]-', d.a.to): die(f'no account {d.a.to}')
    d.post('transfer_out', src, db=pf, text=f'Überweisung an {d.a.to} ' + d.a.text)
    if to: d.post('transfer_in', d.a.to, cr=pf, text=f'Überweisung von {src} ' + d.a.text)
    d.commit()

def c_open(d):
    """Open a current or savings account, for a new or existing customer."""
    d.open_for_business()
    if d.a.phone: die('accounts are opened at this office only')
    b, new = d.a.office[0], None
    nums = Numbers(d.acc, d.cust)
    if d.a.customer:
        c = d.cust.get(d.a.customer)
        if not c or c['bank'] != b: die('no such customer at this bank')
    else:
        if not (d.a.name and d.a.born and d.a.street and d.a.town): die('a new customer needs --name "Last, First" --born YYYY-MM-DD --street --town')
        dt.date.fromisoformat(d.a.born)
        c = new = dict(zip(CUST, (nums.customer(b), b, 'P', d.a.name, d.a.born, d.a.street, d.a.town)))
        d.cust[c['customer']] = c
    if (d.a.product == 'GB') != (c['kind'] == 'F') and d.a.product != 'SP': die('business accounts are for firms, private accounts for persons')
    pf = amount(d.a.amount) if d.a.amount else 0
    n = nums.account(b, d.a.product, d.a.office); k = f'{b}-{d.a.product}-{n}'
    a = dict(zip(ACC, (k, b, d.a.product, n, c['customer'], d.a.office, d.date, 0, 0, 0)))
    d.acc[k], d.bal[k] = a, 0
    if new:
        append(BANK / 'new-customers.csv', CUST, [new])
        append(ROOT / 'sim/world/true_identity.csv', ['customer', 'true_identity'], [{'customer': c['customer'], 'true_identity': 'N' + c['customer']}])
    append(BANK / 'new-accounts.csv', ACC, [a])
    print(f"NEUES KONTO {k} für {c['customer']} {c['name']}")
    if pf: d.post('cash_in', k, cr=pf, cash=pf, text='Ersteinzahlung'); d.commit()

def c_reverse(d):
    old = [t for t in d.txns if t['voucher'] == str(d.a.voucher)]
    if not old: die('no such voucher')
    if old[0]['kind'] == 'reversal': die('a reversal cannot be reversed')
    if old[0]['date'][:7] <= last_closed_month(): die('that month is closed; the matter goes to Accounting')
    if any(t['kind'] == 'reversal' and t['text'].split()[-1] == str(d.a.voucher) for t in d.txns): die('already reversed')
    if old[0]['office'] != d.a.office: die('reverse it at the office that made it')
    d.a.approved = ''
    for t in old: d.post('reversal', t['account'], cr=int(t['debit_pf']), db=int(t['credit_pf']), cash=-int(t['cash_pf']), text=f"{d.a.text} Storno Beleg {d.a.voucher}")
    d.commit()

def c_till(d):
    mine = [t for t in d.txns if t['date'] == d.date and t['office'] == d.a.office and t['teller'] == d.a.teller]
    i = sum(max(0, int(t['cash_pf'])) for t in mine); o = -sum(min(0, int(t['cash_pf'])) for t in mine)
    start, want = amount(d.a.float), 0
    want = start + i - o; have = amount(d.a.counted) if d.a.counted else want
    if any(x['date'] == d.date and x['teller'] == d.a.teller for x in read(BANK / 'tills.csv')): die('already closed')
    append(BANK / 'tills.csv', TILL, [dict(zip(TILL, (d.date, d.a.office, d.a.teller, want, have)))])
    print(f"KASSENABSCHLUSS {d.date} {d.a.office} {d.a.teller}\n  Anfangsbestand {dm(start)}\n  Einzahlungen  {dm(i)}\n  Auszahlungen  {dm(o)}\n  Sollbestand   {dm(want)}\n  Istbestand    {dm(have)}\n  Differenz     {dm(have - want)} DM, {len({t['voucher'] for t in mine})} Belege")

def c_persona(d):
    """For whoever plays the customer, not for the teller: a random existing customer."""
    r = random.Random(d.a.seed)
    k = r.choice([k for k, a in d.acc.items() if k not in d.gone and a['office'] == d.a.office and a['product'] == d.a.product])
    c = d.cust[d.acc[k]['customer']]
    print('YOU ARE', c['name'], 'born', c['born'], 'living at', c['street'], c['town'])
    for x, a in d.acc.items():
        if a['customer'] == c['customer'] and x not in d.gone: print('  you have', x, PRODUCT[a['product']], 'balance', dm(d.bal[x]), 'DM')

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--office', required=True, help='E1 to E3, G1 to G6, R1 to R6')
    p.add_argument('--teller', default='', help='name of the teller on duty')
    p.add_argument('--time', default='', help='HH:MM'); p.add_argument('--phone', action='store_true', help='the other former bank was telephoned')
    p.add_argument('--approved', default='', metavar='NAME', help='officer who approved an exception'); p.add_argument('--text', default='')
    s = p.add_subparsers(dest='cmd', required=True)
    def cmd(name, fn, *args):
        q = s.add_parser(name, help=fn.__doc__); q.set_defaults(fn=fn)
        for a in args: q.add_argument(a) if not a.startswith('?') else q.add_argument('--' + a[1:], default='')
        return q
    cmd('find', c_find, 'name', '?town', '?born'); cmd('card', c_card, 'account'); cmd('deposit', c_deposit, 'account', 'amount')
    cmd('withdraw', c_withdraw, 'account', 'amount'); cmd('cheque-cash', c_cheque_cash, 'account', 'amount', 'cheque')
    cmd('cheque-in', c_cheque_in, 'account', 'amount', 'cheque', 'drawn_on'); cmd('transfer', c_transfer, 'account', 'to', 'amount')
    q = cmd('open', c_open, '?customer', '?name', '?born', '?street', '?town', '?amount'); q.add_argument('product', choices=['GP', 'GB', 'SP'])
    cmd('reverse', c_reverse, 'voucher'); cmd('till', c_till, '?counted').add_argument('--float', default='20.000')
    q = cmd('persona', c_persona); q.add_argument('--product', default='GP'); q.add_argument('--seed', default=None)
    a = p.parse_args()
    if a.cmd not in ('find', 'card', 'persona') and not a.teller: p.error('--teller is required for this')
    with open(BANK / '.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX); a.fn(Desk(a))

if __name__ == '__main__':
    main()
