#!/usr/bin/env python3
"""Card deck of the evening demonstration: every savings account before the last evening of the last closed month, that evening's
postings with three planted mistakes, and the programs. Usage: abend_deck.py > DECK. The totals to expect go to the error output.
What an account took out earlier in the month is not in it, and interest counts only from that evening."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; DEMO = HERE.parent; SAVE = DEMO.parent / 'savings'
sys.path.insert(0, str(DEMO.parent.parent / 'tools'))
from books import *
from daily import month_postings
month = months()[-1].stem; m = int(month[5:]); acc = accounts(); RATE = 550
off = [o['office'] for o in read(BANK / 'offices.csv')]; branch = lambda k: off.index(acc[k]['office']) + 1
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}
rows = month_postings(month); last = max(r[0] for r in rows); rows = [r for r in rows if r[0] == last]
end = {x['account']: int(x['closing_pf']) for x in read(months()[-1]) if acc[x['account']]['product'] == 'SP'}
shut = {r[1] for r in rows if r[2] == 'L'}; new = {r[1] for r in rows if r[2] == 'N'}; gone = closed()
start = {k: v for k, v in end.items() if k not in new and (k not in gone or k in shut)}
for _, k, t, v in rows:
    if k in start: start[k] += -v if t in 'EN' else v
left = 360 - (m - 1) * 30 - min(last.day, 30); day = f'{last:%d%m%y}'
cards = [f"{num[k]}{t}{0 if t == 'L' else v:09d}{j:06d}{day}" + (f"{branch(k):02d}{acc[k]['customer'][:6]}" if t == 'N' else '') for j, (_, k, t, v) in enumerate(sorted(rows, key=lambda r: num[r[1]]), 1)]
quiet = sorted((num[k], v) for k, v in start.items() if k not in {r[1] for r in rows}); low = next(n for n, v in quiet if 5000 < v < 10000); high = next(n for n, v in quiet if v > 500000)
bad = quiet[len(quiet) // 2][0]; bad = bad[:3] + bad[4] + bad[3] + bad[5:] if bad[3] != bad[4] else bad[:7] + str((int(bad[7]) + 1) % 10)
cards += [f'{bad}E{10000:09d}800001{day}', f'{low}A{50000:09d}800002{day}', f'{high}A{350000:09d}800003{day}']
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
if __name__ == '__main__':
    fill = lambda p: p.read_text().replace('@DATUM@', f'{last:%d.%m.%Y}').replace('@TAG@', day)
    for p in (DEMO / 'karte.cobol', HERE / 'meine.cobol', SAVE / 'sparbuch.cobol', SAVE / 'tagliste.cobol', DEMO / 'karte.exec', HERE / 'abend.exec', HERE / 'listen.exec', SAVE / 'stellen.daten'):
        put(f"{p.stem.upper()} {p.suffix[1:].upper()}", fill(p))
    put('ZINSSATZ DATEN', f'0101{RATE:04d}'); put('TAG DATEN', '\n'.join(cards))
    put('SPARANF DATEN', '\n'.join(f"{n}{branch(k):02d}{acc[k]['customer'][:6]:6}{v:011d}{0:09d}000000000{v * left * RATE:015d}{0:012d}" for n, k, v in sorted((num[k], k, v) for k, v in start.items())))
    print(f'{last}: before {len(start)} accounts {dm(sum(start.values()))}, after {dm(sum(end.values()))}, {len(cards)} cards, 3 of them wrong: {bad} {low} {high}', file=sys.stderr)
    for n in ('10000089',): print('for the director', n, dm({num[k]: v for k, v in start.items()}[n]), file=sys.stderr)
