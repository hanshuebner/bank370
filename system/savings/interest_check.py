#!/usr/bin/env python3
"""What the interest on every savings account of the bank must be, if the year ended with the balances of the month: worked out from the postings of
tools/daily.py, counting day by day, not with the running figure the machine keeps. Compares it with the list of ZINSEN, punched into a file.
Usage: interest_check.py YYYY-MM [ZINSLIST-FILE]"""
import collections, math, sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / 'tools'))
from books import *
from daily import month_postings, taken as month_taken
def rates(year):
    """[(day of the year with 30 days a month, percent times 100)], the first one from 1 January; from sim/bank/savings-rates.csv"""
    out = [(1, 0)]
    for x in read(BANK / 'savings-rates.csv'):
        if x['from'] <= f'{year}-01-01': out = [(1, int(x['rate']))]
        elif x['from'][:4] == year: out.append(((int(x['from'][5:7]) - 1) * 30 + min(int(x['from'][8:]), 30), int(x['rate'])))
    return out
def interest(month):
    """account: balance without interest, interest in pf, the running figure of the machine"""
    year, last = month[:4], int(month[5:]); acc = accounts()
    table = rates(year); rate = lambda t: [r for d, r in table if d <= t][-1]; R = [0] + [rate(t) for t in range(1, 361)]; ALL = sum(R)
    first = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{int(year) - 1}-12.csv') if acc[x['account']]['product'] == 'SP'}
    moves, shut, early = collections.defaultdict(list), set(), collections.Counter(); taken = {k: (a - 360, b) for k, (a, b) in month_taken(f'{int(year) - 1}-12').items()} if year > '1974' else {}
    for m in range(1, last + 1):
        for d, k, t, v in month_postings(f'{year}-{m:02d}'):
            day = (m - 1) * 30 + min(d.day, 30)
            if t == 'Z': continue                            # the interest itself
            if t == 'L': shut.add(k); continue
            moves[k].append((day, v if t in 'EN' else -v))
            if t in 'AV':                                # 2,000 DM within 30 days are free; what goes beyond (early in 1974 also without a card of kind V) costs a quarter of the rate for 90 days
                since, sum_ = taken.get(k, (0, 0))
                if not sum_ or day - since >= 30: since, sum_ = day, 0
                over = max(0, sum_ + v - 200000); taken[k] = since, sum_ + v - over; early[k] += Fraction(over * rate(day) * 45, 2)
    gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] <= month}; out = {}
    for k in set(first) | set(moves):
        if k in shut or k in gone: continue
        b = first.get(k, 0); s = 0
        if k in moves:
            earns, falls = [0] * 362, [0] * 362
            for d, v in moves[k]:
                if v > 0: earns[d + 1] += v               # money paid in earns from the next day
                else: falls[d] += v                       # money taken out earned until the day before
            for t in range(1, 361): b += earns[t] + falls[t]; s += b * R[t]
            b += earns[361]
        else: s = b * ALL
        z = max(0, math.floor((s - early[k]) / Fraction(3600000) + Fraction(1, 2))); out[k] = b, z, math.floor(s - early[k])
    return out
if __name__ == '__main__':
    if sys.argv[2:3] == ['figures']:            # the running interest figure in every record of the machine (SPARALT DATEN, punched), with all rates and early withdrawals of the year
        num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; want = {num[k]: f for k, (_, _, f) in interest(sys.argv[1]).items()}; got = {}
        for l in open(sys.argv[3], encoding='latin-1'):
            l = l.rstrip('\r\n').lstrip('\f')
            if l[:8].isdigit() and len(l) >= 60: s = l[45:60]; i, j = '{ABCDEFGHI'.find(s[-1]), '}JKLMNOPQR'.find(s[-1]); got[l[:8]] = int(s) if s.isdigit() else int(s[:-1] + str(max(i, j))) * (-1 if j >= 0 else 1)
        bad = [n for n in want if want[n] != got.get(n)]; print(f'Interest figure compared: {len(want)} accounts, {len(bad)} different', [(n, want[n], got.get(n)) for n in sorted(bad)[:4]]); sys.exit(bool(bad))
    month = sys.argv[1]; num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; want = {num[k]: (z, b + z) for k, (b, z, _) in interest(month).items()}
    print(month, len(want), 'accounts, interest', dm(sum(z for z, _ in want.values())), 'new total', dm(sum(b for _, b in want.values())))
    if len(sys.argv) > 2:
        got = {}; pf = lambda s: int(s.replace('.', '').replace(',', '').replace('-', '') or 0) * (-1 if '-' in s else 1)
        for l in open(sys.argv[2], encoding='latin-1'):
            l = l.lstrip('\f')
            if l[:8].isdigit(): got[l[:8]] = pf(l[12:27].strip()), pf(l[30:45].strip())
        bad = [n for n in set(want) | set(got) if want.get(n) != got.get(n)]
        print('machine', len(got), 'accounts, interest', dm(sum(z for z, _ in got.values())), '-', len(bad), 'different', [(n, want.get(n), got.get(n)) for n in sorted(bad)[:4]]); sys.exit(bool(bad))
