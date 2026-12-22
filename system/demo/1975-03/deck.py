#!/usr/bin/env python3
"""Card deck of the demonstration for 1 March 1975: the closing of the fourth quarter of 1974 for the current accounts of one branch, with the programs written for
OS/360 (GIROABSL, GIRODAT) run under CMS. Usage: deck.py > DECK, totals to expect on stderr. By hand the bank uses the averages of the month-ends, the machine every day."""
import collections, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; GIRO = HERE.parent.parent / 'giro'; sys.path[:0] = [str(GIRO)]
from figures import *
from data import signed, ascii_
STELLE = 'E2'
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
acc, cust = accounts(), customers(); num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; off = [o['office'] for o in read(BANK / 'offices.csv')]
f = quarter_figures('1974-12'); end = tag(dt.date(1974, 12, 31)); half = lambda n, d: (2 * n + d) // (2 * d); mine = sorted((k for k in f if acc[k]['office'] == STELLE), key=num.get)
for p in (GIRO / 'girodat.cobol', GIRO / 'giroabsl.cobol', HERE / 'quartlad.cobol', HERE / 'abfrag.cobol', HERE / 'quartal.exec', HERE / 'abfrag.exec'):
    put(f'{p.stem.upper()} {p.suffix[1:].upper()}', p.read_text().replace('           COPY GIROKTO.\n', (GIRO / 'girokto.copy').read_text()))
put('SATZK DATEN', '311274' + '0050' + '1100' + '00300' + '01200' + '000' + '030')
put('QUART DATEN', '\n'.join(f"{num[k]}{off.index(STELLE) + 1:02d}{acc[k]['product'][1]}{ascii_(cust[acc[k]['customer']]['name'])[:30]:30}{signed(f[k][0], 13)}{signed(int(acc[k]['limit_pf'] or 0), 11)}\n{num[k]}{f[k][1]:015d}{f[k][2]:015d}{end:05d}{f[k][3]:05d}" for k in mine))
old = {x['account']: x for x in read(BANK / 'closings/1974-Q4.csv')}; a, b = (lambda ks: (sum(half(f[k][1] * 50, 3600000) for k in ks), sum(half(f[k][2] * 1100, 3600000) for k in ks)))(f)
s = lambda c: sum(int(x[c]) for x in old.values())
put('QUARTAL BERICHT', f"""EBERSBRUECKER BANK AG    GIROKONTEN, ABSCHLUSS IV. QUARTAL 1974

                                  VON HAND         MASCHINE
                              (MONATSENDEN)      (JEDER TAG)
KONTEN                     {format(len(old), ',').replace(',', '.'):>16} {format(len(f), ',').replace(',', '.'):>16}
HABENZINSEN, DM            {dm(s('interest_paid_pf')):>16} {dm(a):>16}
SOLLZINSEN, DM             {dm(s('interest_charged_pf')):>16} {dm(b):>16}

VON HAND WIRD MIT DEM DURCHSCHNITT DER MONATSENDEN GERECHNET. DA
IST GERADE LOHN EINGEGANGEN. DIE MASCHINE ZAEHLT JEDEN TAG.""")
g = {k: (1200 + 30 * f[k][3]) if acc[k]['product'] == 'GB' else 300 for k in mine}
print(STELLE, len(mine), 'accounts, old', dm(sum(f[k][0] for k in mine)), 'credit', dm(sum(half(f[k][1] * 50, 3600000) for k in mine)), 'debit', dm(sum(half(f[k][2] * 1100, 3600000) for k in mine)), 'fees', dm(sum(g.values())), file=sys.stderr)
for p in ('GP', 'GB'):
    for k in [k for k in mine if acc[k]['product'] == p and f[k][2] > (2 * 10**7 if p == "GB" else 4 * 10**6) and f[k][0] > 0 and f[k][1] > (4 * 10**6 if p == "GB" else 10**6)][:7]: print(num[k], p, dm(f[k][0]), dm(half(f[k][1] * 50, 3600000)), dm(half(f[k][2] * 1100, 3600000)), 'by hand', dm(int(old[k]['interest_paid_pf'])), dm(int(old[k]['interest_charged_pf'])), file=sys.stderr)
