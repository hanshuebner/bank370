#!/usr/bin/env python3
"""The loans of a closed month as the machine gets them, and what must come out. Usage: loans.py YYYY-MM DIR [conv]
DIR: neu (cards for DARLNEU: with conv all open loans as they stood before the month, otherwise the loans opened in the month before), monat (month card for DARLRATE), soll (every loan after the month), plan.
A loan opened in one month pays its first instalment in the next. A customer without a current account pays at the counter."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'giro'))
from data import *
import movements
PART = {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}
def rates(month):
    """What movements.py charges: {loan: (instalment, current account or None)}, and the balances before the month."""
    acc, cust = accounts(), customers(); base = {x['account']: int(x['closing_pf']) for x in read([p for p in months() if p.stem < month][-1])}
    gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] < month}; loans, out = {}, {}
    for k, a in acc.items():
        if a['product'] in PART and a['opened'][:7] < month and k not in gone and base.get(k, 0) < 0: loans.setdefault(a['customer'], {})[k] = min(-base[k], round(int(a['original_pf']) * PART[a['product']] / 100) * 100)
    pays = collections.defaultdict(list)
    for k, a in acc.items():
        if a['product'] in ('GP', 'GB') and a['opened'][:7] < month and k not in gone: pays[a['customer'], 'BL' if a['product'] == 'GB' else 'PL'].append(k)
    for c, l in loans.items():
        for k, v in l.items(): out[k] = (v, sorted(pays.get((c, 'BL' if acc[k]['product'] == 'BL' else 'PL'), []), key=lambda g: (acc[g]['opened'], g)))      # the oldest current account pays
    return out, base, acc, cust
if __name__ == '__main__':
    month, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); r, base, acc, cust = rates(month); conv = 'conv' in sys.argv
    prev = [p.stem for p in months() if p.stem < month][-1]; num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; off = [o['office'] for o in read(BANK / 'offices.csv')]
    after = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{month}.csv')}
    new = sorted((k for k in r if conv or acc[k]['opened'][:7] == prev), key=num.get); wrong = [k for k in r if -after[k] != -base[k] - r[k][0]]
    if wrong: sys.exit(f'{len(wrong)} loans do not follow the rule, first {wrong[0]}')
    with open(out / 'neu', 'w') as f:
        for k in new:
            v, g = r[k]; a = acc[k]; full = round(int(a['original_pf']) * PART[a['product']] / 100) * 100
            f.write(f"{num[k]}{off.index(a['office']) + 1:02d}{a['product'][0]}{int(a['original_pf']):011d}{-base[k]:011d}{full:09d}{num[g[0]] if g else '':8}{month[2:4]}{month[5:]}{ascii_(cust[a['customer']]['name'])[:26]:26}\n")
    moved = {}
    if not conv:                                        # loans whose paying account is another one than a month ago: a card with balance zero
        old = rates(prev)[0]; moved = {k: r[k][1][0] if r[k][1] else '' for k in r if k in old and r[k][1][:1] != old[k][1][:1]}
        lines = (out / 'neu').read_text().splitlines() + [f"{num[k]}00 {0:011d}{0:011d}{0:09d}{num[g] if g else '':8}{'':30}" for k, g in moved.items()]; (out / 'neu').write_text(''.join(l + '\n' for l in sorted(lines)))
    with open(out / 'soll', 'w') as f:
        for k in sorted(r, key=num.get): v, g = r[k]; f.write(f"{num[k]}{-after[k]:011d}{v:011d}{num[g[0]] if g else '':8}{'':42}\n")
    (out / 'monat').write_text(f'{month[2:4]}{month[5:]}{"":76}\n')
    (out / 'plan').write_text(f"month {month}\nnew {len(new)}\nmoved {len(moved)}\nloans {len(r)}\nold {dm(sum(-base[k] for k in r))}\ninstalments {dm(sum(v for v, _ in r.values()))}\ncounter {sum(not g for _, g in r.values())}\nrepaid {sum(after[k] == 0 for k in r)}\nnew_total {dm(sum(-after[k] for k in r))}\n")
    print((out / 'plan').read_text(), end='')
