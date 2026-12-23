#!/usr/bin/env python3
"""Card deck of the demonstration of 1 September 1976 for CMSUSER: the totals of the three ledgers as the first program of the general ledger made them. Usage: deck.py LISTING > DECK (listing of job hsum)."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from books import *
def num(t): k = '}JKLMNOPQR'.find(t[-1]); return -int(t[:-1] + str(k)) if k >= 0 else int(t[:-1] + str('{ABCDEFGHI'.find(t[-1]))) if t[-1] in '{ABCDEFGHI' else int(t)
dm = lambda v: f'{v / 100:,.2f}'.translate(str.maketrans(',.', '.,')); z = lambda v: f'{v:,}'.replace(',', '.')
T = {}
for l in open(sys.argv[1], encoding='latin-1'):
    m = re.match(r'(100|200|310|320|330|340)(\d\d)(\d{6})(\d{7})(\d{14}[\d{}A-R])\s*$', l)
    if m: T[m[1], int(m[2])] = int(m[4]), num(m[5])
NAME = {'100': 'GIROKONTEN, GUTHABEN', '200': 'SPAREINLAGEN', '310': 'GIROKONTEN, UEBERZOGEN', '320': 'PRIVATDARLEHEN', '330': 'HYPOTHEKEN', '340': 'GESCHAEFTSDARLEHEN'}
out = [':READ HAUPTBU BERICHT A1', 'HAUPTBUCH, ERSTER TEIL: SUMMEN DER NEBENBUECHER AM 31. AUGUST 1976', '', f"{'KONTO':34}{'DM':>20}", '-' * 54]
out += [f"{k} {NAME[k]:30}{dm(abs(sum(v[1] for (a, _), v in T.items() if a == k))):>20}" for k in NAME]
out += ['-' * 54, '', 'GIROKONTEN UND SPAREINLAGEN GLEICH DEN BUECHERN AUF DEN PFENNIG.', 'BEI DEN DARLEHEN FEHLEN 9.059.303,00 DM: DIE 471 NEUEN VOM AUGUST', 'KOMMEN ERST MIT DEM LAUF VOM SEPTEMBER DAZU. DAFUER GIBT ES JETZT', 'EIN EIGENES KONTO.']
off = read(BANK / 'offices.csv'); up = lambda s: s.upper().replace('Ä', 'AE').replace('Ö', 'OE').replace('Ü', 'UE').replace('ß', 'SS').replace('SS', 'SS')
out += [':READ STELLEN BERICHT A1', 'DASSELBE NACH GESCHAEFTSSTELLEN, IN TAUSEND DM', '', f"{'':16}{'GIRO':>10}{'SPAREN':>10}{'UEBERZOGEN':>12}{'DARLEHEN':>10}", '-' * 58]
for i, o in enumerate(off, 1):
    g = lambda *k: round(sum(abs(T.get((x, i), (0, 0))[1]) for x in k) / 100000); out.append(f"{up(o['name']):16}{z(g('100')):>10}{z(g('200')):>10}{z(g('310')):>12}{z(g('320', '330', '340')):>10}")
print('\n'.join(out))
