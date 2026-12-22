#!/usr/bin/env python3
"""Card deck for a rehearsal of the conversion: programs, the list of all open savings accounts, and one punched card
per ledger card in batches of 200 with the total added up by hand at the branch. Mistakes are planted. What the machine must
find goes to the error output. Usage: conversion_deck.py [YYYY-MM] [clean], the month-end whose balances are punched (default: the last one); clean plants no mistakes: the cards after all corrections."""
import collections, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
MONTH = sys.argv[1] if len(sys.argv) > 1 else months()[-1].stem
R = random.Random('conversion ' + MONTH)
acc, gone, off = accounts(), {c['account'] for c in read(BANK / 'closures.csv') if c['month'] <= MONTH}, [o['office'] for o in read(BANK / 'offices.csv')]
bal = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{MONTH}.csv')}
rows = [(off.index(acc[x['account']]['office']) + 1, x['old_number'], x['new_number'], acc[x['account']]['customer'][:6], bal[x['account']])
        for x in read(BANK / 'new-numbers.csv') if x['account'] not in gone and x['account'] in bal and acc[x['account']]['product'] == 'SP']
rows.sort()                                             # the drawers are in the order of the old numbers
batches = []
for b in range(1, 16):
    r = [x for x in rows if x[0] == b]; batches += [r[i:i + 200] for i in range(0, len(r), 200)]
def digit(n):
    r = sum(int(c) * w for c, w in zip(n, range(8, 1, -1))) % 11
    return None if r == 1 else str((11 - r) % 11)
CLEAN = 'clean' in sys.argv[2:]
bad, kind = [] if CLEAN else R.sample(range(len(batches)), 40), ['swap', 'amount', 'lost', 'twice', 'branch']
said, cards, good, returned = collections.Counter(), [], [], 0
for i, r in enumerate(batches):
    head = f"B{i + 1:04d}{r[0][0]:02d}{len(r):03d}{sum(x[4] for x in r):011d}"
    k = [[f'{i + 1:04d}', f'{x[0]:02d}', x[2], f'{x[4]:09d}', x[3]] for x in r]; j = R.randrange(len(k) - 1); c = k[j]
    if i in bad[:25]:                                   # caught in the first run
        what = kind[bad.index(i) % 5]; said[what] += 1; returned += 1
        if what == 'swap':
            p = next(p for p in range(2, 7) if c[2][p] != c[2][p + 1]); c[2] = c[2][:p] + c[2][p + 1] + c[2][p] + c[2][p + 2:]
        if what == 'amount': c[3] = f'{int(c[3]) + 9000:09d}'
        if what == 'lost': k.pop(j)
        if what == 'twice': k.insert(j, list(c))
        if what == 'branch': c[1] = f'{r[0][0] % 15 + 1:02d}'
    else:
        if i in bad[25:]:                               # passes the first run, caught in the second
            what = ('customer', 'other account', 'neighbour')[bad.index(i) % 3]; said[what] += 1
            if what == 'customer': c[4] = 'X99999'
            if what == 'other account':
                n = next(str(m) + digit(str(m)) for m in range(1900000 + i, 1999999) if digit(str(m))); c[2] = n
            if what == 'neighbour': c[2] = k[j + 1][2]
        good += k
    cards.append(head); cards += ['K' + ''.join(c) for c in k]
want = {x[2]: (x[0], x[3]) for x in rows}; seen, taken, wrong = set(), {}, 0
for c in sorted(good, key=lambda c: c[2]):              # the same check a second time
    if c[2] in seen or c[2] not in want: wrong += 1; continue
    seen.add(c[2])
    if want[c[2]] != (int(c[1]), c[4]): wrong += 1; continue
    taken[c[2]] = int(c[3])
if __name__ == '__main__':
    for f in ('stapel.cobol', 'abgleich.cobol'): print(f":READ {f.split('.')[0].upper()} COBOL A1"); print((HERE / f).read_text(), end='')
    print(':READ UEBERN EXEC A1'); print((HERE / 'uebern.exec').read_text(), end='')
    print(':READ ZINSSATZ DATEN A1'); print('01010550')
    print(':READ KONTEN LISTE A1')
    for n in sorted(want): print(f'{n}{want[n][0]:02d}{want[n][1]:6}')
    print(':READ KARTEN DATEN A1'); print('\n'.join(cards))
    e = sys.stderr
    print('batches', len(batches), 'returned', returned, 'planted', dict(said), file=e)
    print('cards', len(cards) - len(batches), 'passed on', len(good), dm(sum(int(c[3]) for c in good)), file=e)
    print('taken over', len(taken), dm(sum(taken.values())), 'wrong', wrong, 'missing', len([n for n in want if n not in seen]), file=e)
    for i in range(1, 16): v = [taken[n] for n in taken if want[n][0] == i]; print(i, len(v), dm(sum(v)), file=e)
