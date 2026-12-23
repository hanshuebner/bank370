#!/usr/bin/env python3
"""Card deck of the demonstration of 2 May 1975: the first month of the current accounts side by side with the paper. Usage: deck.py > DECK.
auszuege.txt: statements of 24 April as OS/360 printed them (job qdruck), written by extract.py; april.txt: the table."""
from pathlib import Path
HERE = Path(__file__).resolve().parent
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
put('ABFRAG COBOL', (HERE / 'abfrag.cobol').read_text()); put('AUSZUG EXEC', (HERE / 'auszug.exec').read_text())
put('AUSZUEGE DATEN', (HERE / 'auszuege.txt').read_text()); put('APRIL BERICHT', (HERE / 'april.txt').read_text())
