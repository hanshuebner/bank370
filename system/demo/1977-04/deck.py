#!/usr/bin/env python3
"""Card deck of the demonstration of 1 May 1977 for CMSUSER: the general ledger of April as OS/360 printed it (listing of job hwoche). Usage: deck.py LISTING > DECK, then on CMSUSER `readcard *`, `cobol hkonto`.
Of every account the last 14 evenings on which it moved; debit is plus, credit is minus."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'tools'), str(R / 'system/hauptbuch')]; from vouchers import zoned, CHART
pf = lambda v, s='': int(re.sub(r'\D', '', v)) * (-1 if s == '-' else 1)
pages = {}; day = None
for l in open(sys.argv[1], encoding='latin-1'):
    m = re.search(r'HAUPTBUCH   ABEND VOM +(\d{6})', l)
    if m: day = m[1]; pages[day] = {}
    m = re.match(r' (\d{3}) .{30} +([\d.]+,\d\d)(-?) +([\d.]*,\d\d)(-?) +([\d.]*,\d\d)(-?) +([\d.]+,\d\d)(-?) *$', l)
    if m and day: pages[day][m[1]] = pf(m[2], m[3]), pf(m[4], m[5]), pf(m[6], m[7]), pf(m[8], m[9])
days = sorted(d for d in pages if pages[d]); first, last = pages[days[0]], pages[days[-1]]
art = lambda k: 'E' if '600' <= k < '900' else 'P' if k[0] in '125' else 'A'
assert all(sum(x[3] for x in pages[d].values()) == 0 for d in days)
out = [':READ HKONTO COBOL A1', Path(__file__).with_name('hkonto.cobol').read_text().rstrip(), ':READ HKONTEN DATEN A1']
out += [f'{k}{art(k)}{CHART[k][1]:30.30}{zoned(first[k][0], 15)}{zoned(last[k][3], 15)}'.ljust(80) for k in sorted(last) if k != '900']
out += [':READ HABENDE DATEN A1']
for k in sorted(last):
    m = [(d, pages[d][k]) for d in days if pages[d][k][1] or pages[d][k][2]]
    out += [f'{k}{d[4:]}{d[2:4]}{zoned(x[1], 15)}{zoned(x[2], 15)}{zoned(x[3], 15)}'.ljust(80) for d, x in m[-14:]]
out += [':READ HKONTO EXEC A1', '&CONTROL OFF', 'GLOBAL TXTLIB COB360R', 'FILEDEF SYSOUT TERMINAL', 'FILEDEF FRAGEN TERMINAL (RECFM F LRECL 80 BLOCK 80', 'FILEDEF KONTEN DISK HKONTEN DATEN A1 (RECFM F LRECL 80 BLOCK 80', 'FILEDEF ABENDE DISK HABENDE DATEN A1 (RECFM F LRECL 80 BLOCK 80', 'LOAD HKONTO (CLEAR NOMAP', 'START', '&EXIT 0']
print('\n'.join(out))
