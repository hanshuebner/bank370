#!/usr/bin/env python3
"""Card deck of a real month of the bank's savings accounts: opening balances, and every evening's postings from tools/daily.py.
Usage: month_deck.py YYYY-MM [postings] > DECK. The totals of the paper books go to the error output, and the balances of all accounts to a file if named."""
import collections, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
import datetime as dt
from daily import month_postings
POST = sys.argv[2:3] == ["postings"]              # only the evenings, for accounts that are on the machine already
if POST: del sys.argv[2]
month = sys.argv[1]; y, m = map(int, month.split('-')); RATE = 550
off, acc = [o['office'] for o in read(BANK / 'offices.csv')], accounts()
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}
old = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{str(dt.date(y, m, 1) - dt.timedelta(1))[:7]}.csv')}
gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] < month}
new = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{month}.csv')}
branch = lambda k: off.index(acc[k]['office']) + 1
start = sorted((num[k], k) for k in old if acc[k]['product'] == 'SP' and k not in gone)
rows = month_postings(month); days = sorted({r[0] for r in rows}); left = 360 - (m - 1) * 30
for f in ('sparbuch.cobol', 'monat.exec'): n, t = f.upper().split('.'); print(f':READ {n} {t} A1'); print((HERE / f).read_text().replace('&LETZTER = 22', f'&LETZTER = {len(days)}'), end='')
if not POST: print(':READ ZINSSATZ DATEN A1'); print(f'0101{RATE:04d}'); print(':READ SPARALT DATEN A1')
for n, k in [] if POST else start: print(f"{n}{branch(k):02d}{acc[k]['customer'][:6]:6}{old[k]:011d}{0:09d}{'000000'}000{old[k] * left * RATE:015d}{0:012d}")
for i, d in enumerate(days, 1):
    print(f':READ TAG{i} DATEN A1')
    for j, (_, k, t, v) in enumerate(sorted((r for r in rows if r[0] == d), key=lambda r: num[r[1]]), 1):
        print(f"{num[k]}{t}{0 if t == 'L' else v:09d}{j:06d}{d:%d%m%y}" + (f"{branch(k):02d}{acc[k]['customer'][:6]}" if t == 'N' else ''))
end = {num[k]: v for k, v in new.items() if acc[k]['product'] == 'SP'}; e = sys.stderr
print('accounts', len(start), dm(sum(old[k] for _, k in start)), 'evenings', len(days), 'cards', len(rows), {k: sum(r[2] == k for r in rows) for k in 'EAVNL'}, file=e)
print('paper books at the end', dm(sum(end.values())), file=e)
s = collections.Counter()
for k, v in new.items():
    if acc[k]['product'] == 'SP': s[branch(k)] += v
for i in range(1, 16): print(i, dm(s[i]), file=e)
if len(sys.argv) > 2: Path(sys.argv[2]).write_text(''.join(f'{n} {v}\n' for n, v in sorted(end.items())))
