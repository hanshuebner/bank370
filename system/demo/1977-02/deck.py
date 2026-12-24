#!/usr/bin/env python3
"""Card deck of the demonstration of 1 March 1977 for CMSUSER: the cost accounting of 1976 (tools/costs.py) as a COBOL program on cards with quantities. Usage: deck.py > DECK, then on CMSUSER `readcard *`, `cobol kosten`.
The cost rates and the rates of interest are assumptions; the quantities come from the books."""
import contextlib, io, runpy, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'tools'), str(R / 'system/hauptbuch')]; from vouchers import zoned; sys.argv = ['costs.py', '1976', '.05']
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(str(R / 'tools/costs.py'))
K = g['active']; RATE = g['RATE']; loan = lambda k: k[0] in ('PL', 'BL', 'ML'); cur = lambda k: k[0] in ('GP', 'GB')
def card(name, keys):
    s = lambda f: sum(f(k) for k in keys); vol = s(lambda k: -g['bal'][k] if loan(k) else g['bal'][k] - g['over'][k]); fix = s(lambda k: g['margin'][k]) - vol * .05
    kredit = s(lambda k: g['new'][k] * g['newloan'] + K[k] * g['oldloan'] if loan(k) else 0)
    return f"{name:18.18}{round(s(lambda k: K[k])):06d}{s(lambda k: g['posts'][k]):08d}{round(kredit):09d}{s(lambda k: g['fees'][k]):09d}{zoned(round(fix), 12)}{zoned(round(vol), 14)}".ljust(80)
c4 = lambda v: f'{round(v * 10000):09d}'
head = (c4(g['each']) + c4(g['advice']) + f"{round((1 + g['add']) * 10 ** 6):07d}").ljust(80)
DE = {'GP': 'GIRO PRIVAT', 'GB': 'GIRO GESCHAEFT', 'SP': 'SPAREN', 'TD': 'TERMINGELD', 'PL': 'PRIVATKREDITE', 'BL': 'FIRMENKREDITE', 'ML': 'HYPOTHEKEN'}
up = lambda t: t.upper().replace('Ü', 'UE').replace('ß', 'SS').replace('Ä', 'AE').replace('Ö', 'OE')
out = [':READ KOSTEN COBOL A1', (Path(__file__).with_name('kosten.cobol')).read_text().rstrip()]
out += [':READ MENGEN STELLEN A1', head] + [card(up(g['title_of'][o]), [k for k in K if k[1] == o]) for o in g['offices']]
out += [':READ MENGEN ARTEN A1', head] + [card(DE[p], [k for k in K if k[0] == p]) for p in DE]
out += [':READ KOSTEN EXEC A1', '&CONTROL OFF', 'GLOBAL TXTLIB COB360R', 'FILEDEF SYSOUT TERMINAL', 'FILEDEF FRAGEN TERMINAL (RECFM F LRECL 80 BLOCK 80', 'FILEDEF MENGEN DISK MENGEN &1 A1 (RECFM F LRECL 80 BLOCK 80', 'LOAD KOSTEN (CLEAR NOMAP', 'START', '&EXIT 0']
print('\n'.join(out))
