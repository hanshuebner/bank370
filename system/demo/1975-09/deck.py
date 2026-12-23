#!/usr/bin/env python3
"""Card deck of the demonstration of 1 September 1975: the first programs for the loans, with the loans of one branch and the instalments of August. Usage: deck.py > DECK,
totals to expect on stderr. The programs are those for OS/360 (system/darlehen), run under CMS. fehler.txt: the instalments charged twice."""
import sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; SYS = HERE.parent.parent; DARL = SYS / 'darlehen'; STELLE = '02'
import subprocess
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
with tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable, DARL / 'loans.py', '1975-08', t, 'conv'], check=True, stdout=subprocess.DEVNULL)
    cards = [l for l in open(f'{t}/neu') if l[8:10] == STELLE]; month = open(f'{t}/monat').read(); mine = {l[:8] for l in cards}; soll = [l for l in open(f'{t}/soll') if l[:8] in mine]
for p in ('darlneu', 'darlrate', 'darlausk'): put(f'{p.upper()} COBOL', (DARL / f'{p}.cobol').read_text().replace('           COPY DARLKTO.\n', (DARL / 'darlkto.copy').read_text()))
put('GIRODAT COBOL', (SYS / 'giro/girodat.cobol').read_text())
for p in ('raten', 'darlehen'): put(f'{p.upper()} EXEC', (HERE / f'{p}.exec').read_text())
put('DKARTEN DATEN', ''.join(cards)); put('MONATK DATEN', month); put('DOPPELT BERICHT', (HERE / 'fehler.txt').read_text())
print(len(cards), 'loans, old', sum(int(l[22:33]) for l in cards) / 100, 'instalments', sum(int(l[19:30]) for l in soll) / 100, 'new', sum(int(l[8:19]) for l in soll) / 100, file=sys.stderr)
for kind in 'PBM': print(kind, *[l[:8] for l in cards if l[10] == kind and l[42:50].strip()][3:7], '| counter', *[l[:8] for l in cards if l[10] == kind and not l[42:50].strip()][:2], file=sys.stderr)
