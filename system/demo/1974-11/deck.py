#!/usr/bin/env python3
"""Card deck of the demonstration of 1 November 1974: an evening of the savings accounts in real operation, on a copy. Usage: deck.py DIR > DECK
DIR holds the cards of parallel.py for October. The accounts themselves (SPARBASE, LETZBASE) come from the daily tape of 29 October, see ../README.md."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; SAVE = HERE.parent.parent / 'savings'
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
for p in [SAVE / x for x in ('sparbuch.cobol', 'tagpruef.cobol', 'pruefen.exec', 'taglauf.exec', 'stellen.daten')] + [HERE / x for x in ('kontfrag.cobol', 'kontfrag.exec', 'probe.exec', 'karten.exec', 'panne.exec', 'tagliste.exec')]:
    put(f"{p.stem.upper()} {p.suffix[1:].upper()}", p.read_text())
put('ZINSSATZ DATEN', '01010550')
for n, kind in (('1', ''), ('2', '-gut')): put(f'KARTEN{n} DATEN', ''.join((Path(sys.argv[1]) / f'1974-10-30{kind}.deck').read_text().splitlines(True)[1:]))
