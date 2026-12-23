#!/usr/bin/env python3
"""Card deck of the demonstration of 1 March 1976: three reports for CMSUSER: the morning list by branch, the loans, the response times. Usage: deck.py LISTING MONTH > DECK; LISTING is that of the month's last week.
No customer is named: the lists themselves are for the branches."""
import collections, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from books import *
T = str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss'}); up = lambda s: s.translate(T).upper(); dm = lambda v: f'{v / 100:,.2f}'.translate(str.maketrans(',.', '.,'))
offices = list(read(BANK / 'offices.csv')); name = [up(o['name']) for o in offices]; n = lambda s: int(re.sub(r'[.,]', '', s))
rows, b = [], 0; text = open(sys.argv[1], encoding='latin-1').read(); text = text[text.rindex('GIROMORG'):]
for l in text.split('\n'):
    if 'AM ABEND' in l: m = re.search(r'STELLE +(\d+)', l); b = int(m[1]) if m else 0
    m = re.match(r'\f?(\d{8}) (.{27}) (.{14})(\d{8}) *([\d.]+,\d\d) *([\d.]+,\d\d)([- ]) *([\d.]+,\d\d) *([\d.]+,\d\d)  (\w) *(\d+)', l)
    if m: rows.append((b, m[3].strip(), n(m[5]), m[10], int(m[11])))
c = collections.Counter((r[0], 'G' if r[3] == 'G' else 'E') for r in rows); out = [':READ MORGEN BERICHT A1', 'MORGENLISTE NACH DEM ABEND DES 27. FEBRUAR 1976', '', 'GESCHAEFTSSTELLE    POSTEN   JETZT GEDECKT   ZU ENTSCHEIDEN', '-' * 60]
for i, o in enumerate(name, 1): out.append(f"{o:18}{c[i, 'G'] + c[i, 'E']:8}{c[i, 'G']:16}{c[i, 'E']:17}")
if c[0, 'E']: out.append(f"{'ZAHLUNGSVERKEHR':18}{c[0, 'E']:8}{0:16}{c[0, 'E']:17}")
out += ['-' * 60, f"{'ALLE':18}{len(rows):8}{sum(r[3] == 'G' for r in rows):16}{sum(r[3] != 'G' for r in rows):17}"]
acc = accounts(); K = {'PL': 'PRIVATKREDIT', 'BL': 'GESCHAEFTSKREDIT', 'ML': 'BAUDARLEHEN'}; k, s = collections.Counter(), collections.Counter()
for x in read(BANK / f'months/{sys.argv[2]}.csv'):
    p = acc[x['account']]['product']
    if p in K and int(x['closing_pf']) < 0: k[p] += 1; s[p] -= int(x['closing_pf'])
out += [':READ DARLEHEN BERICHT A1', 'DIE DARLEHEN AUF DER MASCHINE, ENDE FEBRUAR 1976', '', 'ART                   ANZAHL       RESTSCHULD DM', '-' * 48] + [f'{K[p]:18}{k[p]:10}{dm(s[p]):>20}' for p in K] + ['-' * 48, f"{'ALLE':18}{sum(k.values()):10}{dm(sum(s.values())):>20}"]
out += [':READ ANTWORT BERICHT A1', 'WIE LANGE WARTET DIE KASSE? STAERKSTE STUNDE, GERECHNET FUER DIE ECHTE 145', '', '9 VON 10 AUSKUENFTEN KOMMEN INNERHALB VON        BESTENFALLS  SCHLIMMSTENFALLS', '-' * 76,
    f"{'PROGRAMM VON HEUTE':48}{'5,3 SEK':>11}{'STAU':>17}", f"{'NEUES PROGRAMM, GANZES BILD':48}{'2,9 SEK':>11}{'11,8 SEK':>17}", f"{'NUR WAS SICH AENDERT':48}{'1,2 SEK':>11}{'4,0 SEK':>17}", f"{'DAZU SCHNELLERE LEITUNGEN':48}{'0,7 SEK':>11}{'2,9 SEK':>17}", '-' * 76, f"{'GRENZE':48}{'3,0 SEK':>11}{'3,0 SEK':>17}"]
print('\n'.join(out))
