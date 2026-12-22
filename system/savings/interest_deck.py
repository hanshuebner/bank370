#!/usr/bin/env python3
"""Card deck for a trial year 1974: programs, savings accounts of the last month-end as opening balances, seven
evenings of invented postings of every kind, and two changes of the interest rate in the middle of the year. What the machine must reach is worked out here in another way:
a list of movements per account, and interest counted day by day. It goes to the error output."""
import collections, math, random, sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
DAYS, R = ['310174', '150374', '110474', '150674', '110774', '160974', '301274'], random.Random('interest 1974')
acc, gone, off = accounts(), closed(), [o['office'] for o in read(BANK / 'offices.csv')]
bal = {x['account']: int(x['closing_pf']) for x in read(months()[-1])}
num = [(x['new_number'], x['account']) for x in read(BANK / 'new-numbers.csv') if x['account'] not in gone and x['account'] in bal]
sav = sorted(p for p in num if acc[p[1]]['product'] == 'SP')
spare = R.sample(sorted(n for n, k in num if acc[k]['product'] == 'GP'), 400)       # valid numbers without a savings account
RATES = [(1, 550), (91, 600), (271, 525)]                       # from day, rate; the program learns each one only shortly before
def rate(t): return [r for d, r in RATES if d <= t][-1]
EARN = [0]
for t in range(1, 361): EARN.append(EARN[-1] + rate(t))
class Account:
    """Movements are kept as a list; balances are always added up from it."""
    def __init__(self, branch, first=0): self.branch, self.first, self.moves, self.notice, self.free, self.end, self.early = branch, first, [], None, (0, 0), None, 0
    def balance(self): return self.first + sum(v if a == 'E' else -v for _, a, v in self.moves)
    def interest(self, stop=361):
        """On each day counts what lies there since yesterday and is not fetched today."""
        days = stop - 1 if stop < 361 else 360
        if not self.moves: s = self.first * EARN[days]
        else: s = sum(rate(t) * (self.first + sum(v if a == 'E' and d < t else -v if a == 'A' and d <= t else 0 for d, a, v in self.moves)) for t in range(1, days + 1))
        s -= self.early
        return max(0, math.floor(Fraction(s, 3600000) + Fraction(1, 2)))         # nobody pays interest on savings
    def fetch(self, day, v):
        """True if v may be fetched today; keeps the notice and the 2,000 DM of 30 days."""
        if v > self.balance(): return False
        part = min(v, self.notice[1]) if self.notice and day >= self.notice[0] else 0
        rest, (since, sum_) = v - part, self.free
        if rest and (not sum_ or day - since >= 30): since, sum_ = day, 0
        if rest and sum_ + rest > 200000: self.free = (since, sum_); return False
        self.free = (since, sum_ + rest)
        if part: self.notice = (self.notice[0], self.notice[1] - part) if self.notice[1] > part else None
        return True
A = {n: Account(off.index(acc[k]['office']) + 1, bal[k]) for n, k in sav}
who = {n: acc[k]['customer'][:6] for n, k in sav}
busy = R.sample(list(A), 2500); evenings, count, paid, last = [], collections.Counter(), {}, []
def post(day, art, n, v, c):
    """What the program must do with one card; returns whether it is accepted."""
    a = A.get(n)
    if art == 'N':
        if a: return False
        a = A[n] = Account(c[0]); a.moves.append((day, 'E', v)); return True
    if not a or a.end: return False
    if art == 'E': a.moves.append((day, 'E', v))
    elif art == 'A':
        if not a.fetch(day, v): return False
        a.moves.append((day, 'A', v))
    elif art == 'V':                                    # early: a quarter of the rate for 90 days on what goes beyond notice and limit
        if v > a.balance(): return False
        part = min(v, a.notice[1]) if a.notice and day >= a.notice[0] else 0; rest, (since, sum_) = v - part, a.free
        if rest and (not sum_ or day - since >= 30): since, sum_ = day, 0
        over = max(0, sum_ + rest - 200000); a.free = (since, sum_ + rest - over)
        if part: a.notice = (a.notice[0], a.notice[1] - part) if a.notice[1] > part else None
        a.early += math.floor(Fraction(over * rate(day) * 45, 2) + Fraction(1, 2)); a.moves.append((day, 'A', v))
    elif art == 'K':
        if a.notice or not 0 < v <= a.balance(): return False
        a.notice = (day + 90, v)
    elif art == 'L':
        v = a.balance()
        if not a.fetch(day, v): return False
        a.end, paid[n] = day, a.interest(day); a.moves.append((day, 'A', v))
    elif art in 'SR':
        was = (c, 'E' if art == 'S' else 'A', v)
        if art == 'S' and v > a.balance(): return False
        a.moves.remove(was)
        if art == 'R' and c >= a.free[0]: a.free = (a.free[0], max(0, a.free[1] - v))
    return True
for i, d in enumerate(DAYS):
    day = (int(d[2:4]) - 1) * 30 + min(int(d[:2]), 30); cards = []
    for n in R.sample(busy, 1400):
        for art in R.choice(('E', 'A', 'E', 'A', 'E', 'A', 'AA', 'EA', 'K', 'K', 'L', 'LE', 'N', 'V', 'V', 'AV')):
            v = round(R.lognormvariate(math.log(400), 1) * 100)
            if art == 'V': v = R.choice((v, 250000, 400000))
            if art == 'K' or (art == 'A' and A[n].notice and R.random() < .7): v = R.choice((v, 300000, A[n].notice[1] if A[n].notice else 500000))
            cards.append((n, art, v, d, None))
    for n in spare[i * 50:i * 50 + 60]: cards.append((n, 'N', R.randrange(100, 900000), d, (R.randrange(1, 16), 'NEU' + n[-4:-1])))   # ten come twice
    for n, art, v, d0, _ in R.sample(last, min(60, len(last))): cards.append((n, 'S' if art == 'E' else 'R', v, d0, (int(d0[2:4]) - 1) * 30 + min(int(d0[:2]), 30)))
    cards.sort(key=lambda c: c[0]); last, out = [], []
    for j, (n, art, v, d0, c) in enumerate(cards, 1):
        ok = post(day, art, n, v, c); count[art if ok else 'refused'] += 1
        if ok and art in 'EA': last.append((n, art, v, d0, None))
        out.append(f"{n}{art}{v if art != 'L' else 0:09d}{j:06d}{d0}" + (f'{c[0]:02d}{c[1]:6}' if art == 'N' and c else ''))
    evenings.append(out)
left = {n: a for n, a in A.items() if not a.end}; z = {n: a.interest() for n, a in left.items()}
if __name__ == '__main__':
    for f in ('sparbuch.cobol', 'zinsen.cobol', 'satzneu.cobol'): print(f":READ {f.split('.')[0].upper()} COBOL A1"); print((HERE / f).read_text(), end='')
    print(':READ JAHR EXEC A1'); print((HERE / 'jahr.exec').read_text(), end=''); print(':READ ZINSSATZ DATEN A1'); print(f'0101{RATES[0][1]:04d}')
    for i, (d, r) in zip((3, 7), RATES[1:]): print(f':READ AEND{i} DATEN A1'); print(f'{(d - 1) % 30 + 1:02d}{(d - 1) // 30 + 1:02d}{r:04d}')
    print(':READ SPARALT DATEN A1')
    for n, k in sav: print(f"{n}{A[n].branch:02d}{who[n]:6}{bal[k]:011d}{0:09d}311273000{bal[k] * 360 * RATES[0][1]:015d}{0:012d}")
    for i, c in enumerate(evenings, 1): print(f':READ TAG{i} DATEN A1'); print('\n'.join(c))
    e, b = sys.stderr, {n: a.balance() for n, a in left.items()}
    for i in range(1, 16): print(i, dm(sum(z[n] for n in z if left[n].branch == i)), dm(sum(b[n] + z[n] for n in z if left[n].branch == i)), file=e)
    print('total', len(z), dm(sum(b.values())), dm(sum(z.values())), dm(sum(b.values()) + sum(z.values())), file=e)
    print('closed', len(paid), 'interest paid', dm(sum(paid.values())), 'cards', dict(count), file=e)
    if len(sys.argv) > 1: Path(sys.argv[1]).write_text(''.join(f'{n} {z[n]} {b[n] + z[n]}\n' for n in z) + ''.join(f'{n} closed {v}\n' for n, v in paid.items()))
