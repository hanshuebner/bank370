#!/usr/bin/env python3
"""Card deck for the evening posting run: program, savings accounts of the last month-end, and one invented
day of postings with planted mistakes, sorted by account as the card sorter does it. The results that
the machine must reach by itself go to the error output."""
import collections, math, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
DAY, R = '140673', random.Random('1973-06-14')
acc, gone, off = accounts(), closed(), [o['office'] for o in read(BANK / 'offices.csv')]
bal = {x['account']: int(x['closing_pf']) for x in read(months()[-1])}
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}
sav = sorted((num[k], k) for k in num if acc[k]['product'] == 'SP' and k not in gone and k in bal)
def digit(n):
    r = sum(int(c) * w for c, w in zip(n, range(8, 1, -1))) % 11
    return None if r == 1 else str((11 - r) % 11)
cards = []
def card(n, art, pf): cards.append([n, art, f'{pf:09d}'])
for n, k in R.sample(sav, 1990):
    if R.random() < .6: card(n, 'E', max(100, round(R.lognormvariate(math.log(150), .7) * 100)))
    elif bal[k] >= 100: card(n, 'A', min(bal[k], 200000, max(100, round(R.lognormvariate(math.log(210), .7) * 100))))
poor = [(n, k) for n, k in sav if 1000 < bal[k] < 100000]
for n, k in R.sample(poor, 4): card(n, 'A', bal[k] + 100)                              # more than there is
rich = [n for n, k in sav if bal[k] > 500000]; used = {c[0] for c in cards}
for n in R.sample([n for n in rich if n not in used], 6): card(n, 'A', 250000)          # needs notice
for n in R.sample([n for n in rich if n not in used], 3):                               # two withdrawals, together too much
    card(n, 'A', 150000); card(n, 'A', 90000)
for n, k in R.sample(sav, 6): card(n[:3] + n[4] + n[3] + n[5:], 'E', 5000) if n[3] != n[4] else card(n[:7] + str((int(n[7]) + 1) % 10), 'E', 5000)
others = [num[k] for k in num if acc[k]['product'] == 'GP' and k in bal]
for n in R.sample(others, 3): card(n, 'E', 7500)                                       # not a savings account
free = [f'19{i:05d}' for i in R.sample(range(100000), 9)]
for n in [f + digit(f) for f in free if digit(f)][:2]: card(n, 'E', 7500)              # number never given out
n = R.choice(sav)[0]; card(n, 'X', 1000); cards.append([R.choice(sav)[0], 'E', '00012A500'])
cards.sort(key=lambda c: c[0])
cards = [c + [f'{i:06d}'] for i, c in enumerate(cards, 1)]
# the same evening, calculated a second time
b, out, no, tot, br = {n: bal[k] for n, k in sav}, collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
branch = {n: off.index(acc[k]['office']) + 1 for n, k in sav}
for n, art, pf, _ in cards:
    why = ('check digit' if digit(n[:7]) != n[7] else 'no account' if n not in b else 'amount' if not pf.isdigit() else 'kind' if art not in 'EA'
           else 'balance' if art == 'A' and int(pf) > b[n] else 'notice' if art == 'A' and out[n] + int(pf) > 200000 else '')
    if why: no[why] += 1; continue
    v = int(pf); no[art] += 1; tot[art] += v; b[n] += v if art == 'E' else -v; br[branch[n], art] += v
    if art == 'A': out[n] += v
if __name__ == '__main__':
    print(':READ SPARBUCH COBOL A1'); print((HERE / 'sparbuch.cobol').read_text(), end='')
    print(':READ BUCHEN EXEC A1'); print((HERE / 'sparbuch.exec').read_text(), end='')
    print(':READ ZINSSATZ DATEN A1'); print('01010550')
    print(':READ SPARALT DATEN A1')
    for n, k in sav: print(f"{n}{branch[n]:02d}{acc[k]['customer'][:6]:6}{bal[k]:011d}{0:09d}{'310573'}000{bal[k] * 360 * 550:015d}{0:012d}")
    print(':READ POSTEN DATEN A1')
    for n, art, pf, slip in cards: print(f'{n}{art}{pf}{slip}{DAY}')
    e = sys.stderr
    print(len(sav), 'accounts, old', dm(sum(bal[k] for _, k in sav)), '| in', no['E'], dm(tot['E']), '| out', no['A'], dm(tot['A']), '| new', dm(sum(b.values())), file=e)
    print('refused', sum(v for k, v in no.items() if k not in 'EA'), {k: v for k, v in no.items() if k not in 'EA'}, file=e)
    for i in range(1, 16): print(i, dm(br[i, 'E']), dm(br[i, 'A']), dm(sum(v for n, v in b.items() if branch[n] == i)), file=e)
