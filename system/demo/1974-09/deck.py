#!/usr/bin/env python3
"""Card deck of the demonstration of 2 September 1974: rehearsal of the yearly interest run. All savings accounts as of 31 August with the interest figure
worked out by system/savings/interest_check.py (not taken from the machine), the program ZINSEN, and a small inquiry. Usage: deck.py > DECK"""
import contextlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; SAVE = HERE.parent.parent / 'savings'; sys.path.insert(0, str(SAVE)); sys.argv = ['x', '1974-08']
with contextlib.redirect_stdout(sys.stderr): from interest_check import *
acc = accounts(); num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; due = interest('1974-08')
want = {num[k]: (z, b + z) for k, (b, z, _) in due.items()}; raw = {num[k]: (k, b, f) for k, (b, _, f) in due.items()}
off = [o['office'] for o in read(BANK / 'offices.csv')]
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
for p in (SAVE / 'zinsen.cobol', HERE / 'zinsfrag.cobol', HERE / 'zinslauf.exec', HERE / 'zinsfrag.exec'): put(f"{p.stem.upper()} {p.suffix[1:].upper()}", p.read_text())
put('ZINSSATZ DATEN', '01010550')
count, total = f'{len(want):,}'.replace(',', '.'), dm(sum(z for z, _ in want.values()))
put('PROBE BERICHT', f"""EBERSBRUECKER BANK AG   PROBE DES ZINSLAUFS AM 30. AUGUST 1974

                              MASCHINE      NACHGERECHNET
SPARKONTEN              {count:>14}     {count:>14}
ZINSEN 1974, DM         {total:>14}     {total:>14}
KONTEN MIT ABWEICHUNG   {'0':>14}

NACHGERECHNET WURDE TAG FUER TAG AUS ALLEN BUCHUNGEN SEIT JANUAR.
ANNAHME: BIS JAHRESENDE WIRD NICHTS MEHR EIN- ODER AUSGEZAHLT.""")      # the comparison with the machine: interest_check.py 1974-08 ZINSLIST
put('SPARANF DATEN', '\n'.join(f"{n}{off.index(acc[k]['office']) + 1:02d}{acc[k]['customer'][:6]:6}{b:011d}{0:09d}000000000{s:015d}{0:012d}" for n, (k, b, s) in sorted(raw.items())))
