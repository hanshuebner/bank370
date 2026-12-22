#!/usr/bin/env python3
"""Card deck of the demonstration of 2 July 1974: the cards of one evening as they were punched, in packs by branch, with the mistakes of the
parallel run; the same packs corrected; all savings accounts before that evening; and what two months of parallel run have found.
Usage: deck.py YYYY-MM-DD DIRECTORY > DECK. DIRECTORY comes from: parallel.py YYYY-MM DIRECTORY check. Interest counts only from that evening."""
import collections, datetime as dt, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; DEMO = HERE.parent; SAVE = DEMO.parent / 'savings'; sys.path.insert(0, str(DEMO.parent.parent / 'tools'))
from books import *
from daily import month_postings
d, P = dt.date.fromisoformat(sys.argv[1]), Path(sys.argv[2]); month = str(d)[:7]; acc = accounts(); RATE = 550
off = [o['office'] for o in read(BANK / 'offices.csv')]; branch = lambda k: off.index(acc[k]['office']) + 1
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; rows = [r for r in month_postings(month) if r[0] >= d]
end = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{month}.csv') if acc[x['account']]['product'] == 'SP'}
shut = {r[1] for r in rows if r[2] == 'L'}; new = {r[1] for r in rows if r[2] == 'N'}; gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] <= month}
start = {k: v for k, v in end.items() if k not in new and (k not in gone or k in shut)}
for _, k, t, v in rows:
    if k in start: start[k] += -v if t in 'EN' else v
left = 360 - (d.month - 1) * 30 - min(d.day, 30); plan = {x['date']: x for x in read(P / 'plan.csv')}
def put(name, text): print(f':READ {name} A1'); print(text.rstrip('\n'))
fill = lambda p: p.read_text().replace('@DATUM@', f'{d:%d.%m.%Y}').replace('@TAG@', f'{d:%d%m%y}').replace('WEITER MIT  abend', 'WEITER MIT  pruefen')
for p in (DEMO / 'karte.cobol', SAVE / 'sparbuch.cobol', SAVE / 'tagpruef.cobol', DEMO / 'karte.exec', HERE / 'karten.exec', HERE / 'pruefen.exec', HERE / 'richtig.exec', HERE / 'abend.exec', SAVE / 'stellen.daten'): put(f"{p.stem.upper()} {p.suffix[1:].upper()}", fill(p))
put('ZINSSATZ DATEN', f'0101{RATE:04d}'); body = lambda f: (P / f).read_text().split('\n', 1)[1]
put('STAPEL DATEN', body(f'{d}.deck')); put('STAPROH DATEN', body(f'{d}.deck')); put('STAPGUT DATEN', body(f'{d}-gut.deck'))
ms = [m.stem[:7] for m in sorted((BANK / 'parallel').glob('*-evenings.csv')) if m.stem[:7] <= month]; ev = {m: [x for x in read(BANK / f'parallel/{m}-evenings.csv')] for m in ms}; mi = {m: read(BANK / f'parallel/{m}-mistakes.csv') for m in ms}
kinds = {'two digits of the number swapped': 'KONTONUMMER VERTAUSCHT', 'two digits of the amount swapped': 'BETRAG VERTAUSCHT', 'card forgotten': 'KARTE VERGESSEN', 'card punched twice': 'KARTE DOPPELT'}
t = ['EBERSBRUECKER BANK AG   PARALLELLAUF DER SPARKONTEN', '', f"{'':28}" + ''.join(f"{m[5:]}.{m[:4]:>4}   " for m in ms), f"{'ABENDE':28}" + ''.join(f'{len(ev[m]):>7}   ' for m in ms), f"{'KARTEN':28}" + ''.join(f"{sum(int(x['cards']) for x in ev[m]):>7}   " for m in ms)]
t += [f'{b:28}' + ''.join(f"{sum(x['mistake'] == a for x in mi[m]):>7}   " for m in ms) for a, b in kinds.items()] + [f"{'LOCHFEHLER ZUSAMMEN':28}" + ''.join(f'{len(mi[m]):>7}   ' for m in ms)]
t += [f"{'ABWEICHUNG AM MONATSENDE':28}" + ''.join(f"{int(ev[m][-1]['difference_pf']):>7}   " for m in ms)]
put('ERGEBNIS BERICHT', '\n'.join(t))
put('SPARANF DATEN', '\n'.join(f"{n}{branch(k):02d}{acc[k]['customer'][:6]:6}{v:011d}{0:09d}000000000{v * left * RATE:015d}{0:012d}" for n, k, v in sorted((num[k], k, v) for k, v in start.items())))
print(f"{d}: before {len(start)} accounts {dm(sum(start.values()))}, after {dm(int(plan[str(d)]['paper_pf']))}, {plan[str(d)]['branches_wrong']} branches wrong\n" + '\n'.join(t), file=sys.stderr)
