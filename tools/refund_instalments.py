#!/usr/bin/env python3
"""Once, in August 1975: what borrowers with two current accounts paid twice since January 1974 (tools/movements.py charged every account). Writes sim/bank/refunds.csv.
Every account gets back what it paid in place of the older one, with 7% simple interest from the month of the charge to August."""
import collections, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / d) for d in ('system/darlehen', 'system/giro')]
from loans import rates
from books import *
from movements import paying_accounts
back, interest, lost = collections.Counter(), collections.Counter(), 0
closed_ = {x['account'] for x in read(BANK / 'closures.csv')}; acc = accounts()
for m in [p.stem for p in months() if '1974-01' <= p.stem <= '1975-07']:
    left = 12 * 1975 + 8 - 12 * int(m[:4]) - int(m[5:])
    for loan, (v, ks) in rates(m)[0].items():
        if len(ks) < 2: continue
        payer = next(iter(paying_accounts(ks, acc).values()))
        for k in ks:
            if k == payer: continue
            to = k if k not in closed_ else payer if payer not in closed_ else next((a for a, x in acc.items() if x['customer'] == acc[k]['customer'] and x['product'] == acc[k]['product'] and a not in closed_), '')
            if not to: lost += v; print('no account left:', k, dm(v)); continue
            back[to] += v; interest[to] += v * .07 * left / 12
with open(BANK / 'refunds.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['month', 'account', 'amount_pf', 'interest_pf', 'note'])
    for k in sorted(back): w.writerow(['1975-08', k, back[k], round(interest[k]), 'loan instalments charged twice'])
print(len(back), 'accounts', len({acc[k]['customer'] for k in back}), 'customers', dm(sum(back.values())), 'interest', dm(sum(round(v) for v in interest.values())), 'no account left', dm(lost))
