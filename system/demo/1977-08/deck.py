#!/usr/bin/env python3
"""Card deck of the demonstration of 1 September 1977 for CMSUSER: a day at the counters by branch. Usage: deck.py DAY-DIRECTORY GIRO-FILE SAVINGS-FILE > DECK, then on CMSUSER `readcard *`, `cobol kasstag`.
From what the counters were told on 1 August 1977 (told.jsonl of system/kasse/desk.py, compared with the journal that evening): number and sum by branch, current accounts and savings apart. No account leaves the journal."""
import collections, csv, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'tools'), str(R / 'system/kasse')]; import movements
d, files = Path(sys.argv[1]), sys.argv[2:]; told = [x for x in map(json.loads, open(d / 'told.jsonl')) if x['what'] == 'posting']
want = collections.Counter(); sign = collections.defaultdict(list)
for art, f in zip('GS', files):
    for l in open(f):
        k, s, v, _, ok = l.split()
        if ok == 'J': want[s] += int(v); sign[k, int(v)].append((s, art))
branch = [b for b, x in movements.COUNTERS.items() if x <= '1977-08-01']; places = [b for b in branch for _ in (1, 2)]
name = {r['office']: r['name'].upper().replace('ß', 'SS').replace('Ü', 'UE').replace('Ö', 'OE').replace('Ä', 'AE') for r in csv.DictReader(open(R / 'sim/bank/offices.csv', encoding='utf-8'))}
tot = {(b, h): [0, 0, 0, 0] for b in branch for h in 'GS'}
for x in told: s, art = sign[x['account'], x['amount']].pop(0); t = tot[places[x['place'] - 1], art]; i = 0 if s == '+' else 2; t[i] += 1; t[i + 1] += x['amount']
assert not any(sign.values()) and (sum(t[1] for t in tot.values()), sum(t[3] for t in tot.values())) == (want['+'], want['-']), 'not as in the books'
print({h: [sum(t[i] for (_, y), t in tot.items() if y == h) for i in range(4)] for h in 'GS'}, file=sys.stderr)
out = [':READ KASSTAG COBOL A1', Path(__file__).with_name('kasstag.cobol').read_text().rstrip(), ':READ KASSTAG DATEN A1']
out += [f'{b}{h}{name[b]:20.20}{a:07d}{v:015d}{n:07d}{w:015d}'.ljust(80) for (b, h), (a, v, n, w) in tot.items()]
out += [':READ KASSTAG EXEC A1', '&CONTROL OFF', 'GLOBAL TXTLIB COB360R', 'FILEDEF SYSOUT TERMINAL', 'FILEDEF FRAGEN TERMINAL (RECFM F LRECL 80 BLOCK 80', 'FILEDEF SUMMEN DISK KASSTAG DATEN A1 (RECFM F LRECL 80 BLOCK 80', 'LOAD KASSTAG (CLEAR NOMAP', 'START', '&EXIT 0']
print('\n'.join(out))
