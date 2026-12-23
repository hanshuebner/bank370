#!/usr/bin/env python3
"""The conversion of the current accounts: every open account with the balance of the closed month, limit, name and branch, as one "week" without evenings for parallel.sh.
Usage: convert.py YYYY-MM DIR, the last month on paper only. The list for the branches (accounts and total per branch) goes to stdout."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import *
month, out = sys.argv[1], Path(sys.argv[2]) / 'w1'; y, m = int(month[:4]), int(month[5:]); acc, cust = accounts(), customers(); out.mkdir(parents=True, exist_ok=True)
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; offices = [(o['office'], o['name']) for o in read(BANK / 'offices.csv')]; off = [o for o, _ in offices]; gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] <= month}
bal = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{month}.csv') if acc[x['account']]['product'] in ('GP', 'GB') and x['account'] not in gone}; ks = sorted(bal, key=num.get); count, total = collections.Counter(), collections.Counter()
with open(out / 'stamm', 'w') as f, open(out / 'soll', 'w') as g:
    for k in ks:
        a = acc[k]; f.write(f"{num[k]}{off.index(a['office']) + 1:02d}{a['product'][1]}O{ascii_(cust[a['customer']]['name'])[:30]:30}{signed(bal[k], 13)}{signed(int(a['limit_pf'] or 0), 11)}{y % 100 * 360 + m * 30:05d}\n"); g.write(f'{num[k]}{signed(bal[k], 13)}\n'); count[a['office']] += 1; total[a['office']] += bal[k]
(out / 'plan').write_text(f'conversion {month} accounts {len(ks)} total {dm(sum(bal.values()))}\n')
for o, n in offices: print(f'{o} {n:24}{count[o]:>7}{dm(total[o]):>18}')
print(f"{'':27}{len(ks):>7}{dm(sum(bal.values())):>18}")
