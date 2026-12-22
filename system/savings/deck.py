#!/usr/bin/env python3
"""Card deck for the savings test: the program and every open savings account as of the last month-end.
The control totals, which the machine must reach by itself, go to the error output."""
import collections, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
acc, gone, off = accounts(), closed(), [o['office'] for o in read(BANK / 'offices.csv')]
bal = {x['account']: int(x['closing_pf']) for x in read(months()[-1])}
n, t = collections.Counter(), collections.Counter()
print(':READ SPARSUM COBOL A1'); print((HERE / 'sparsum.cobol').read_text(), end='')
print(':READ SPARKTO DATEN A1')
for x in read(BANK / 'new-numbers.csv'):
    k = x['account']; a = acc[k]
    if a['product'] != 'SP' or k in gone or k not in bal: continue
    o = off.index(a['office']) + 1; n[o] += 1; t[o] += bal[k]
    print(f"{x['new_number']}{o:02d}{a['customer']}{bal[k]:011d}")
for o in range(1, 16): print(o, off[o - 1], n[o], dm(t[o]), file=sys.stderr)
print('total', sum(n.values()), dm(sum(t.values())), file=sys.stderr)
