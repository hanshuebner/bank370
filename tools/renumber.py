#!/usr/bin/env python3
"""New account numbers: seven digits and a modulus 11 check digit (decision 25).
Gives one to every open account that has none yet; numbers once given never change."""
from books import *
FILE = BANK / 'new-numbers.csv'

def check_digit(base):
    """Weights 2 to 8 from the right. None: this number has no check digit and is not used."""
    r = sum(int(c) * w for c, w in zip(reversed(base), range(2, 9))) % 11
    return None if r == 1 else '0' if r == 0 else str(11 - r)

def valid(n): return len(n) == 8 and n.isdigit() and n[0] != '0' and check_digit(n[:7]) == n[7]

def assign():
    have = read(FILE); known = {x['account'] for x in have}; gone = closed()
    base = max([int(x['new_number'][:7]) for x in have] or [999999]); out = []
    for a in sorted((a for k, a in accounts().items() if k not in known and k not in gone), key=lambda a: (a['opened'], a['account'])):
        base += 1
        while check_digit(str(base)) is None: base += 1
        out.append({'new_number': str(base) + check_digit(str(base)), 'account': a['account'], 'old_number': a['number'], 'given': clock()['date']})
    if out: append(FILE, ['new_number', 'account', 'old_number', 'given'], out)
    return len(out)

if __name__ == '__main__': print(assign(), 'numbers given')
