#!/usr/bin/env python3
"""Write the month-end balance sheet. Usage: ledger.py YYYY-MM project_cost_dm

Monthly results accumulate in sim/finance/result.csv.
sim/finance/entries.csv holds single entries of Accounting: loan losses, tax, dividend, purchases (month, item, amount, note).
Simplifications: income and cost are one twelfth of 1972; loan losses are booked
at year-end; cash and bank balances take up the difference. New rates of October 1973
change the income; unpaid interest is not shown as a liability.
"""
import csv, sys, collections
from books import *
month, project = sys.argv[1], int(sys.argv[2]) * 100
prod = {k: a['product'] for k, a in accounts().items()}
t = collections.Counter()
for x in csv.DictReader(open(ROOT / f'sim/bank/months/{month}.csv', encoding='utf-8')):
    p, v = prod[x['account']], int(x['closing_pf'])
    t['CA' if p in ('GP', 'GB') and v >= 0 else 'BL' if p in ('GP', 'GB') else p] += v
M = 10**8
res = ROOT / 'sim/finance/result.csv'
rows = [r for r in csv.reader(open(res))][1:] if res.exists() else []
rows = [r for r in rows if r[0] < month]
Y = month[:4]; own = [(e['month'], e['item'], int(e['amount_pf'])) for e in read(ROOT / 'sim/finance/entries.csv') if e['month'] <= month]
inc, staff, other = round(20.5 * M / 12), round(7.0 * M / 12), round(5.0 * M / 12)
if month >= '1974-04': staff = round(staff * 1.11)      # pay talks of 1974, assumed like the public service
if month >= '1975-04': staff = round(staff * 1.06)      # pay talks of 1975, assumed like the public service (6%)
if month >= '1977-04': staff = round(staff * 1.05 * 1.05)      # pay talks of 1976 (5%, assumed; forgotten until March 1977, the year before is made good in entries.csv) and of 1977 (5%, assumed)
if month >= '1973-10':       # decided on 3 September 1973: savings 5.5% (Rodenau had 4.25%), business loans and overdrafts +1%
    sp = collections.Counter()
    for x in csv.DictReader(open(ROOT / f'sim/bank/months/{month}.csv', encoding='utf-8')):
        if prod[x['account']] == 'SP': sp[x['account'][0]] += int(x['closing_pf'])
    less = .01 if month >= '1975-10' else .005 if month >= '1975-04' else 0        # decided on 28 February 1975: savings 5.0%, business loans and overdrafts half a percent less; decided on 29 August 1975: the same again from October
    inc += round((-t['BL'] * (.01 - less) - (sp['E'] + sp['G']) * (.01 - less) - sp['R'] * (.0125 - less)) / 12)
if month >= '1975-06': inc += round(80 * M * .03 / 12)     # decided on 30 May 1975: 80 million DM of bonds instead of balances at other banks (difference of 3% assumed)
inc += sum(int(x['fees_pf']) for x in read(BANK / 'unpaid.csv') if x['month'] == month)     # 5 DM for a returned check, from April 1976
rows.append([month, inc, staff, other, project, inc - staff - other - project])
with open(res, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['month', 'income_pf', 'staff_pf', 'other_pf', 'project_pf', 'result_pf']); w.writerows(rows)
year = sum(int(r[5]) for r in rows if r[0][:4] == Y); before = sum(int(r[5]) for r in rows if r[0][:4] < Y)
L = {'Current accounts': t['CA'], 'Term deposits': t['TD'], 'Savings deposits': t['SP'], 'Due to banks': 64 * M, 'Other liabilities': 20 * M,
     'Share capital and reserves': 42 * M, 'Result of the last year': before, 'Result for the year to date': year, 'Provision for loan losses': 0, 'Provision for tax': 0}
A = {'Securities': 75 * M, 'Business loans and overdrafts': -t['BL'], 'Personal loans': -t['PL'], 'Mortgage loans': -t['ML'], 'Premises and other': 20 * M}
for m, item, v in own:
    if item == 'Result' and m[:4] == Y: L['Result for the year to date'] += v
    elif item == 'Result': L['Result of the last year'] += v
    elif item in L: L[item] += v
    elif item in A: A[item] += v
    else: sys.exit(f'unknown item in entries.csv: {item}')
L = {k: v for k, v in L.items() if v or not k.startswith(('Prov', 'Result of'))}
A = {'Cash, Bundesbank and other banks': sum(L.values()) - sum(A.values()), **A}
with open(ROOT / f'sim/finance/balance-{month}.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['side', 'item', 'amount_pf'])
    w.writerows([('A', k, v) for k, v in A.items()] + [('L', k, v) for k, v in L.items()])
for k, v in {**A, 'TOTAL': sum(A.values()), **L}.items(): print(f'{k:36}{v / M:10.3f}')
