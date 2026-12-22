#!/usr/bin/env python3
"""Card deck of the demonstration of 2 January 1975: the interest of 1974 on a copy of all savings accounts, and the first statements of the current accounts.
Usage: deck.py > DECK. The accounts are the books of the simulation, which equal the bank's machine (yearend.sh compares every one)."""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; SAVE = HERE.parent.parent / 'savings'; sys.path.insert(0, str(SAVE))
from interest_check import *
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
acc = accounts(); num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; off = [o['office'] for o in read(BANK / 'offices.csv')]; due = interest('1974-12')
for p in (SAVE / 'zinsen.cobol', SAVE / 'jahrzins.exec', HERE / 'zinsfrag.cobol', HERE / 'zinsfrag.exec', HERE / 'anfang.exec'):
    put(f"{p.stem.upper()} {p.suffix[1:].upper()}", p.read_text().replace('ZINSLIST DATEN C1', 'ZINSLIST DATEN A1'))
put('ZINSSATZ DATEN', '01010550')
put('SPARANF DATEN', '\n'.join(f"{num[k]}{off.index(acc[k]['office']) + 1:02d}{acc[k]['customer'][:6]:6}{b:011d}{0:09d}000000000{f:015d}{0:012d}" for k, (b, _, f) in sorted(due.items(), key=lambda t: num[t[0]])))
total = dm(sum(z for _, z, _ in due.values())); n = f'{len(due):,}'.replace(',', '.')
put('JAHR BERICHT', f"""EBERSBRUECKER BANK AG       ZINSEN DER SPARKONTEN

                               1973, VON HAND   1974, MASCHINE
SPARKONTEN                             53.000 {n:>16}
ZINSEN, DM                      11.146.790,25 {total:>16}
ARBEIT                      ABENDS BIS 2. JAN.   EINIGE SEKUNDEN
STICHPROBE / PRUEFUNG              500 KONTEN      ALLE KONTEN
FALSCH                                     11                0

1974 WURDE JEDES KONTO MIT EINEM ZWEITEN PROGRAMM TAG FUER TAG
NACHGERECHNET.""")
prints = (HERE.parent.parent.parent / 'runs/prints/DRUCK3/00042.txt').read_text(encoding='utf-8', errors='replace').splitlines(); out = []
for k in ('10002375', '10005188'):
    i = next(i for i, l in enumerate(prints) if 'KONTO ' + k in l)
    j = next(j for j in range(i, i + 40) if 'NEUER SALDO' in prints[j]); out += [re.sub(r'^ {8}', '', l)[:78] for l in prints[i:j + 1]] + ['']
put('AUSZUG MUSTER', '\n'.join(['GIROKONTEN: AUSZUEGE AUS DEM PROBELAUF MIT DEM 31. OKTOBER 1974', ''] + out))
