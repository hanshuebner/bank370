#!/usr/bin/env python3
"""Card deck of the demonstration of 1 January 1976: two reports for CMSUSER, the interest of the year and the busiest hour. Usage: deck.py COUNT > DECK; COUNT is the output of tools/peak.py."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from books import *
T = str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss'}); up = lambda s: s.translate(T).upper()
dm = lambda v: f'{v / 100:,.2f}'.translate(str.maketrans(',.', '.,')); acc = accounts(); off = {o['office']: up(o['name']) for o in read(BANK / 'offices.csv')}
def year(y):
    c, n = collections.Counter(), collections.Counter()
    for x in read(BANK / f'closings/{y}-savings.csv'): o = acc[x['account']]['office']; c[o] += int(x['interest_pf']); n[o] += 1
    return c, n
(a, _), (b, n) = year(1974), year(1975)
out = [':READ JAHR BERICHT A1', 'ZINSEN DER SPARKONTEN IM JAHR 1975', '', 'GESCHAEFTSSTELLE      KONTEN     ZINSEN 1974 DM     ZINSEN 1975 DM', '-' * 64]
out += [f'{off[o]:18}{n[o]:10}{dm(a[o]):>19}{dm(b[o]):>19}' for o in off] + ['-' * 64, f"{'ALLE':18}{sum(n.values()):10}{dm(sum(a.values())):>19}{dm(sum(b.values())):>19}"]
out += [':READ STUNDE BERICHT A1', 'DIE STAERKSTE STUNDE AM SCHALTER, OKTOBER UND NOVEMBER 1975', '', '                    KASSEN  BUCHUNGEN  ABFRAGEN  BILDSCHIRME', '                            JE STUNDE  JE STUNDE    BELEGT', '-' * 60]
for l in open(sys.argv[1]):
    w = l.split('|')
    if len(w) == 3 and not l.startswith('branch'): h, m = w[0], w[1].split(); name = up(h[:16].strip()); out.append(f"{'ALLE' if name == 'BANK' else name:18}{h[16:].split()[0]:>8}{m[0]:>11}{m[1]:>10}{m[2].replace('.', ','):>13}")
print('\n'.join(out))
