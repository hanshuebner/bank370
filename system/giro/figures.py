#!/usr/bin/env python3
"""The current accounts day by day over a quarter: balance before the closing, pfennig times days in credit and in debit, number of postings.
Usage: figures.py YYYY-MM (last month of the quarter). Also used by tools/month.py from June 1975 and for the demonstrations.
Interest runs from the day of a movement (30 days a month); a new account counts from its opening, one closed in the quarter is left out."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from books import *
from movements import current_accounts
def tag(d): return d.year % 100 * 360 + (d.month - 1) * 30 + min(d.day, 30)
def opening(a):
    d = dt.date.fromisoformat(a['opened'])                          # from April 1975 the day of the first posting, as on the machine
    if a['opened'] < '1975-04': return d
    n = next_business_day(d - dt.timedelta(1))
    while n.month != d.month or not business_day(n): n -= dt.timedelta(1)      # opened on the last weekend of a month (28 February 1976): the Friday before
    return n
def one_month(month, acc, cust, seed):
    """postings of a closed month, from the books before it: base, [(day, account, credit, debit, kind)]"""
    before = [m for m in months() if m.stem < month][-1]; base = {x['account']: int(x['closing_pf']) for x in read(before)}; gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] < month}
    for t in read(BANK / f'counter/{month}.csv'): base[t['account']] = base.get(t['account'], 0) + int(t['credit_pf']) - int(t['debit_pf'])
    old = {k: a for k, a in acc.items() if a['opened'][:7] < month}; loans = {}; part = {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}
    for k, a in old.items():
        if a['product'] in part and k not in gone: loans.setdefault(a['customer'], {})[k] = min(-base[k], round(int(a['original_pf']) * part[a['product']] / 100) * 100) if base.get(k, 0) < 0 else 0
    posts, _, bal, _ = current_accounts(month, base, old, cust, gone, loans, seed); return base, posts, bal
def quarter_figures(month, last=None, fresh=None):
    """account: [balance, day figure in credit, in debit, postings]. last: (base, posts, bal) of the month itself when it is not closed yet, fresh: accounts opened in it and their balance"""
    y, m = int(month[:4]), int(month[5:]); acc, cust, seed = accounts(), customers(), clock()['seed']; end = tag(dt.date(y, m, 30 if m != 2 else 28)); out = {}
    for i in (m - 2, m - 1, m):
        mm = f'{y}-{i:02d}'; base, posts, bal = last if last and i == m else one_month(mm, acc, cust, seed); start = y % 100 * 360 + (i - 1) * 30
        for k in bal: out.setdefault(k, [base[k], 0, 0, 0, start])[0] = base[k]
        for d, k, c, b, _ in sorted(posts, key=lambda p: p[0]):
            o = out[k]; t = tag(d); o[1 if o[0] > 0 else 2] += abs(o[0]) * (t - o[4]); o[4] = t; o[0] += c - b; o[3] += 1
        for k, a in acc.items():
            if a['opened'][:7] == mm and a['product'] in ('GP', 'GB') and (i < m or last):  out[k] = [0, 0, 0, 1, tag(opening(a))]
        if i < m:
            shut = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] == mm}; out = {k: v for k, v in out.items() if k not in shut}
            closing = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{mm}.csv')}
            for k, o in out.items():
                if k not in bal: o[0] = closing[k]                   # opened in this month
                elif not (mm[5:] in ('03', '06', '09', '12')): assert o[0] == closing[k], (mm, k, o, closing[k])
        elif last:
            for k in fresh or {}: out[k][0] = fresh[k]
    for k, o in out.items(): o[1 if o[0] > 0 else 2] += abs(o[0]) * (end - o[4])
    return {k: o[:4] for k, o in out.items()}
if __name__ == '__main__':
    f = quarter_figures(sys.argv[1]); half = lambda n, d: (2 * n + d) // (2 * d)
    print(len(f), 'accounts', dm(sum(o[0] for o in f.values())), 'credit', dm(sum(half(o[1] * 50, 3600000) for o in f.values())), 'debit', dm(sum(half(o[2] * 1100, 3600000) for o in f.values())))
    old = {x['account']: x for x in read(BANK / f"closings/{sys.argv[1][:4]}-Q{int(sys.argv[1][5:]) // 3}.csv")}
    bad = [k for k in f if k in old and f[k][0] != int(old[k]['new_balance_pf']) - int(old[k]['interest_paid_pf']) + int(old[k]['interest_charged_pf']) + int(old[k]['fees_pf'])]
    print('against the books before the closing:', len(old), 'accounts,', len(bad), 'different', bad[:3]); print('by hand: credit', dm(sum(int(x['interest_paid_pf']) for x in old.values())), 'debit', dm(sum(int(x['interest_charged_pf']) for x in old.values())), 'fees', dm(sum(int(x['fees_pf']) for x in old.values())))
