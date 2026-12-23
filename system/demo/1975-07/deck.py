#!/usr/bin/env python3
"""Card deck of the demonstration of 1 July 1975: the first quarterly closing of the current accounts on the machine. Usage: deck.py > DECK.
auszuege.txt: the first settlements as OS/360 printed them on 30 June (job qabr), written by extract.py; quartal.txt: the table. The search program is the one of May."""
from pathlib import Path
HERE = Path(__file__).resolve().parent; MAY = HERE.parent / '1975-05'
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
put('ABFRAG COBOL', (MAY / 'abfrag.cobol').read_text().replace('HEUTE KEIN AUSZUG', 'KEINE ABRECHNUNG')); put('ABRECH EXEC', (MAY / 'auszug.exec').read_text().replace('KONTOAUSZUEGE EINES ABENDS', 'ABRECHNUNGEN DES QUARTALS'))
put('AUSZUEGE DATEN', (HERE / 'auszuege.txt').read_text()); put('QUARTAL BERICHT', (HERE / 'quartal.txt').read_text())
