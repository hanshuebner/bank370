#!/usr/bin/env python3
"""Card deck for a trial year 1974: programs, savings accounts of the last month-end as opening balances, five
evenings of invented postings. The interest that the machine must reach is counted here in another
way, day by day, and goes to the error output."""
import collections, math, random, sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
DAYS, R = ['310174', '010374', '140674', '110774', '301274'], random.Random('interest 1974')
acc, gone, off = accounts(), closed(), [o['office'] for o in read(BANK / 'offices.csv')]
bal = {x['account']: int(x['closing_pf']) for x in read(months()[-1])}
sav = sorted((x['new_number'], x['account']) for x in read(BANK / 'new-numbers.csv') if acc[x['account']]['product'] == 'SP' and x['account'] not in gone and x['account'] in bal)
b = {n: bal[k] for n, k in sav}; branch = {n: off.index(acc[k]['office']) + 1 for n, k in sav}
moves, took, evenings, refused = collections.defaultdict(list), {}, [], 0
busy = [n for n, _ in R.sample(sav, 2500)]                        # they come more than once, so windows and dates matter
for d in DAYS:
    day = (int(d[2:4]) - 1) * 30 + min(int(d[:2]), 30); cards = []
    for i, n in enumerate(sorted(R.sample(busy, 1500)), 1):
        art, v = R.choice('EA'), round(R.lognormvariate(math.log(400), 1) * 100); cards.append(f'{n}{art}{v:09d}{i:06d}{d}')
        if art == 'A':
            first, sum_ = took.get(n, (0, 0))
            if not sum_ or day - first >= 30: first, sum_ = day, 0
            if v > b[n] or sum_ + v > 200000: refused += 1; continue
            took[n] = (first, sum_ + v)
        b[n] += v if art == 'E' else -v; moves[n].append((day, art, v))
    evenings.append(cards)
def interest(n, start):
    """Day by day: on each of 360 days, what lies there since yesterday and is not fetched today."""
    s = sum(start + sum(v if a == 'E' and d < t else -v if a == 'A' and d <= t else 0 for d, a, v in moves[n]) for t in range(1, 361)) if moves[n] else start * 360
    return math.floor(Fraction(s * 45, 360000) + Fraction(1, 2))
z = {n: interest(n, bal[k]) for n, k in sav}
if __name__ == '__main__':
    for f in ('sparbuch.cobol', 'zinsen.cobol'): print(f":READ {f.split('.')[0].upper()} COBOL A1"); print((HERE / f).read_text(), end='')
    print(':READ JAHR EXEC A1'); print((HERE / 'jahr.exec').read_text(), end=''); print(':READ SPARALT DATEN A1')
    for n, k in sav: print(f"{n}{branch[n]:02d}{acc[k]['customer'][:6]:6}{bal[k]:011d}{0:09d}311273000{bal[k] * 360:013d}")
    for i, c in enumerate(evenings, 1): print(f':READ TAG{i} DATEN A1'); print('\n'.join(c))
    e = sys.stderr
    for i in range(1, 16): print(i, dm(sum(z[n] for n in z if branch[n] == i)), dm(sum(b[n] + z[n] for n in z if branch[n] == i)), file=e)
    print('total', len(z), dm(sum(b.values())), dm(sum(z.values())), dm(sum(b.values()) + sum(z.values())), 'refused', refused, file=e)
    if len(sys.argv) > 1: Path(sys.argv[1]).write_text(''.join(f'{n} {z[n]} {b[n] + z[n]}\n' for n in z))
