#!/usr/bin/env python3
"""Write the month-end balance sheet. Usage: ledger.py YYYY-MM project_cost_dm

One month only so far: accumulated profit from earlier months must be passed in
through sim/finance/result.csv, which this tool maintains.
Simplifications: income and cost are one twelfth of 1972; loan losses are booked
at year-end; cash and bank balances take up the difference.
"""
import csv, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
month, project = sys.argv[1], int(sys.argv[2]) * 100
prod = {a['account']: a['product'] for a in csv.DictReader(open(ROOT / 'sim/bank/accounts.csv', encoding='utf-8'))}
t = collections.Counter()
for x in csv.DictReader(open(ROOT / f'sim/bank/months/{month}.csv', encoding='utf-8')):
    p, v = prod[x['account']], int(x['closing_pf'])
    t['CA' if p in ('GP', 'GB') and v >= 0 else 'BL' if p in ('GP', 'GB') else p] += v
M = 10**8
res = ROOT / 'sim/finance/result.csv'
rows = [r for r in csv.reader(open(res))][1:] if res.exists() else []
rows = [r for r in rows if r[0] < month]
inc, staff, other = round(20.5 * M / 12), round(7.0 * M / 12), round(5.0 * M / 12)
rows.append([month, inc, staff, other, project, inc - staff - other - project])
with open(res, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['month', 'income_pf', 'staff_pf', 'other_pf', 'project_pf', 'result_pf']); w.writerows(rows)
year = sum(int(r[5]) for r in rows)
L = {'Current accounts': t['CA'], 'Term deposits': t['TD'], 'Savings deposits': t['SP'], 'Due to banks': 64 * M, 'Other liabilities': 20 * M,
     'Share capital and reserves': 42 * M, 'Result for the year to date': year}
A = {'Securities': 75 * M, 'Business loans and overdrafts': -t['BL'], 'Personal loans': -t['PL'], 'Mortgage loans': -t['ML'], 'Premises and other': 20 * M}
A = {'Cash, Bundesbank and other banks': sum(L.values()) - sum(A.values()), **A}
with open(ROOT / f'sim/finance/balance-{month}.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['side', 'item', 'amount_pf'])
    w.writerows([('A', k, v) for k, v in A.items()] + [('L', k, v) for k, v in L.items()])
for k, v in {**A, 'TOTAL': sum(A.values()), **L}.items(): print(f'{k:36}{v / M:10.3f}')
