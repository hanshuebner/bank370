#!/usr/bin/env python3
"""Card deck of the demonstration of 1 July 1976 for CMSUSER: the first week at the counters of Handwerkerhof, one screen of the counters' program, the half-year's end. Usage: deck.py WORK > DECK.
WORK holds day-1976-06-01 to -04 (system/kasse/week.sh) with told.jsonl and bild. The customer of the screen is made unknown."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from books import *
work = Path(sys.argv[1]); z = lambda v: f'{v:,}'.replace(',', '.'); dm = lambda v: f'{v / 100:,.2f}'.translate(str.maketrans(',.', '.,'))
out = [':READ WOCHE BERICHT A1', 'DIE ERSTE WOCHE AN DER KASSE, GESCHAEFTSSTELLE HANDWERKERHOF', '', f"{'TAG':10}{'BUCHUNGEN':>10}{'EINGEZAHLT DM':>17}{'AUSGEZAHLT DM':>17}{'ABGELEHNT':>11}{'DIFFERENZ':>11}", '-' * 76]; sums = [0] * 4
for i in range(1, 5):
    x = [json.loads(l) for l in open(work / f'day-1976-06-0{i}/told.jsonl')]; p = [y for y in x if y['what'] == 'posting']; books_ = (open(work / f'g7606/w{i}/kasse').read() + open(work / f'p7606/1976-06-0{i}.kasse').read()).split('\n')
    sign = {}
    for l in books_:
        if l and l.split()[4] == 'J': k, s, v = l.split()[:3]; sign[s] = sign.get(s, 0) + int(v)
    assert len(p) == sum(1 for l in books_ if l and l.split()[4] == 'J') and sum(y['amount'] for y in p) == sum(sign.values())
    r = [len(p), sign.get('+', 0), sign.get('-', 0), sum(y['what'] == 'refused' for y in x)]; sums = [a + b for a, b in zip(sums, r)]
    out.append(f"{f'{i}. JUNI':10}{z(r[0]):>10}{dm(r[1]):>17}{dm(r[2]):>17}{r[3]:>11}{'KEINE':>11}")
out += ['-' * 76, f"{'SUMME':10}{z(sums[0]):>10}{dm(sums[1]):>17}{dm(sums[2]):>17}{sums[3]:>11}{'KEINE':>11}", '', 'JEDE BUCHUNG WURDE ABENDS EIN ZWEITES MAL GERECHNET.', 'ABGELEHNT: KEINE DECKUNG, KONTO ODER SCHECK GESPERRT.']
b = [l.rstrip() for l in (work / 'day-1976-06-04/bild').read_text().split('\n')]; acct = next(l.split()[1] for l in b if 'KONTONUMMER' in l)
b = [('NAME               MUSTER, KUNDE' if l.strip().startswith('NAME ') else l.replace(acct, '12345678')) for l in b]; b = [l for l in b if l]      # with empty lines it would not fit on the screen of CMS
out += [':READ KASSE BILD A1', 'EIN BILD DES KASSENPROGRAMMS (KUNDE UNKENNTLICH)', '-' * 76] + [' ' + l.strip() if 'NAME ' in l else l[:79] for l in b] + ['-' * 76]
print('\n'.join(out))
