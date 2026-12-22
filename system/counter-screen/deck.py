#!/usr/bin/env python3
"""Card deck for the counter screen: programs and every open account as of the last month-end.
deck.py data gives only the two files of accounts, for the change of the month."""
import datetime as dt, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent.parent / 'tools'), str(HERE.parent / 'demo')]
from books import *
from deck_text import text, punch, KIND
acc, cust, gone = accounts(), customers(), closed()
last = months()[-1]; bal = {x['account']: int(x['closing_pf']) for x in read(last)}
off = {o['office']: o['name'] for o in read(BANK / 'offices.csv')}
rows = []
for x in read(BANK / 'new-numbers.csv'):
    k = x['account']
    if k in gone or k not in bal: continue
    a = acc[k]
    rows.append(x['new_number'] + text(cust[a['customer']]['name'], 23) + a['customer'][:6].ljust(6) + text(KIND[a['product']], 11)
                + text(off[a['office']], 14) + text(x['old_number'], 7) + punch(bal[k]))
rows.sort()
half = len(rows) // 2; y, m = map(int, last.stem.split('-'))
end = (dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(1)).strftime('%d.%m.%Y')
head = f"{'0' * 8}{end}{half + 1:06d}{len(rows) - half:06d}{rows[half - 1][:8]}".ljust(80)
if sys.argv[1:] != ['data']:
    for name, f in (('BILD ASSEMBLE', 'bild.assemble'), ('SCHALTER COBOL', 'schalter.cobol'), ('PROFILE EXEC', 'profile.exec')):
        print(f':READ {name} A1'); print((HERE / f).read_text(), end='')
print(':READ KONTEN1 DATEN A1'); print(head); print('\n'.join(rows[:half]))
print(':READ KONTEN2 DATEN A1'); print('\n'.join(rows[half:]))
print(len(rows), 'accounts as of', end, file=sys.stderr)
