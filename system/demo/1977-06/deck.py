#!/usr/bin/env python3
"""Card deck of the demonstration of 1 July 1977 for CMSUSER: what a savings rate costs in a year. Usage: deck.py YYYY-MM > DECK, then on CMSUSER `readcard *`, `cobol zinsfrag`.
Only totals leave the savings accounts: number and sum by branch and size of the balance (month's end, books equal to the machine)."""
import csv, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'system/hauptbuch')]; from vouchers import zoned
rows = lambda f: csv.DictReader(open(R / 'sim/bank' / f, encoding='utf-8'))
SIZES = [(100000, 'UNTER 1.000'), (500000, '1.000 BIS UNTER 5.000'), (1000000, '5.000 BIS UNTER 10.000'), (2000000, '10.000 BIS UNTER 20.000'), (10 ** 15, '20.000 UND MEHR')]
office = {r['account']: r['office'] for f in ('accounts.csv', 'new-accounts.csv') for r in rows(f) if r['product'] == 'SP'}
name = {r['office']: r['name'].upper().replace('ß', 'SS').replace('Ü', 'UE').replace('Ö', 'OE').replace('Ä', 'AE') for r in rows('offices.csv')}
tot = {(o, i): [0, 0] for o in name for i in range(len(SIZES))}
for r in rows(f'months/{sys.argv[1]}.csv'):
    b = int(r['closing_pf'])
    if r['account'] in office and b: t = tot[office[r['account']], next(i for i, (top, _) in enumerate(SIZES) if b < top)]; t[0] += 1; t[1] += b
books = sum(int(r['closing_pf']) for r in rows(f'months/{sys.argv[1]}.csv') if r['account'].split('-')[1] == 'SP'); assert sum(t[1] for t in tot.values()) == books, books
print(f"{sum(t[0] for t in tot.values())} accounts, {sum(t[1] for t in tot.values()) / 1e8:.3f} million", file=sys.stderr)
out = [':READ ZINSFRAG COBOL A1', Path(__file__).with_name('zinsfrag.cobol').read_text().rstrip(), ':READ ZINSFRAG DATEN A1']
out += [f'{o}{i + 1}{name[o]:20.20}{SIZES[i][1]:24.24}{n:07d}{zoned(b, 15)}'.ljust(80) for (o, i), (n, b) in tot.items()]
out += [':READ ZINSFRAG EXEC A1', '&CONTROL OFF', 'GLOBAL TXTLIB COB360R', 'FILEDEF SYSOUT TERMINAL', 'FILEDEF FRAGEN TERMINAL (RECFM F LRECL 80 BLOCK 80', 'FILEDEF SUMMEN DISK ZINSFRAG DATEN A1 (RECFM F LRECL 80 BLOCK 80', 'LOAD ZINSFRAG (CLEAR NOMAP', 'START', '&EXIT 0']
print('\n'.join(out))
