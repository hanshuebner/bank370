#!/usr/bin/env python3
"""Card deck of the April demonstration: program, start command and 100 accounts as of the last month-end."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
acc, cust, bal = accounts(), customers(), {x['account']: int(x['closing_pf']) for x in read(months()[-1])}
gone = closed(); office = {o['office']: o['name'] for o in read(BANK / 'offices.csv')}
KIND = dict(GP='PRIVATGIRO', GB='GESCH.GIRO', SP='SPARKONTO', TD='FESTGELD', PL='PRIVATDARL.', BL='GESCH.DARL.', ML='HYPOTHEK')
def text(s, n):
    s = s.replace('ß', 'ss').upper()
    for a, b in (('Ä', 'AE'), ('Ö', 'OE'), ('Ü', 'UE')): s = s.replace(a, b)
    return s.encode('ascii', 'replace').decode()[:n].ljust(n)
def punch(b):
    """Eleven digits; a minus is punched over the last one, as COBOL expects it."""
    d = f'{abs(b):011d}'
    return d[:10] + '}JKLMNOPQR'[int(d[10])] if b < 0 else d
new = [x for x in read(BANK / 'new-numbers.csv') if x['account'] not in gone and x['account'] in bal]
new = new[7::len(new) // 100][:100]
rows = []
for x in new:
    a = acc[x['account']]; b = bal[x['account']]
    rows.append(x['new_number'] + text(cust[a['customer']]['name'], 26) + text(KIND[a['product']], 12) + text(office[a['office']], 14)
                + text(x['old_number'], 7) + punch(b))
if __name__ == '__main__':
    print(':READ KONTO COBOL A1'); print((HERE / 'konto.cobol').read_text(), end='')
    print(':READ AUSKUNFT EXEC A1'); print((HERE / 'auskunft.exec').read_text(), end='')
    print(':READ KONTEN DATEN A1'); print('\n'.join(rows))
    print('control total', dm(sum(bal[x['account']] for x in new)), 'first', new[0]['new_number'], file=sys.stderr)
