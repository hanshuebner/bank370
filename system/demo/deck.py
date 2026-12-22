#!/usr/bin/env python3
"""Card deck of the demonstration: program, start command and 100 accounts as of the last month-end."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
acc, cust, bal = accounts(), customers(), {x['account']: int(x['closing_pf']) for x in read(months()[-1])}
gone = closed(); office = {o['office']: o['name'] for o in read(BANK / 'offices.csv')}
from deck_text import text, punch, KIND
new = [x for x in read(BANK / 'new-numbers.csv') if x['account'] not in gone and x['account'] in bal]
new = new[7::len(new) // 100][:100]
rows = []
import datetime as dt
y, m = map(int, months()[-1].stem.split('-')); END = (dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(1)).strftime('%d.%m.%Y')
for x in new:
    a = acc[x['account']]; b = bal[x['account']]
    rows.append(x['new_number'] + text(cust[a['customer']]['name'], 26) + text(KIND[a['product']], 12) + text(office[a['office']], 14)
                + text(x['old_number'], 7) + punch(b))
if __name__ == '__main__':
    print(':READ KONTO COBOL A1'); print((HERE / 'konto.cobol').read_text().replace('31.08.1973', END), end='')
    print(':READ AUSKUNFT EXEC A1'); print((HERE / 'auskunft.exec').read_text(), end='')
    print(':READ KONTEN DATEN A1'); print('\n'.join(rows))
    print('control total', dm(sum(bal[x['account']] for x in new)), 'first', new[0]['new_number'], file=sys.stderr)
