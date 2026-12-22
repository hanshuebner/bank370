#!/usr/bin/env python3
"""Compare the listing of a week's jobs with the plan of evenings.py. Usage: week_check.py WEEK-DIRECTORY"""
import re, sys
from pathlib import Path
d = Path(sys.argv[1]); lines = [l.rstrip().lstrip('\f') for l in open(d / 'list', encoding='latin-1')]; num = lambda s: int(re.sub(r'[.,]', '', s.rstrip('-')) or 0) * (-1 if s.endswith('-') else 1)
part, name = {}, None
for l in lines:
    m = re.match(r'//(\w+) +JOB ', l)
    if m: name = m[1]; part[name] = []
    elif name: part[name].append(l)
def get(job, key, n=0, col=-1):
    hit = [l for l in part.get(job, []) if l.startswith(key)]
    return num(hit[n].split()[col]) if len(hit) > n else None
bad = 0
for l in open(d / 'plan'):
    x = l.split()
    if x[0] == 'evening':
        job = 'QTAG' + x[1]; want = dict(standing=int(x[7]), unpaid=int(x[10]), unpaid_pf=num(x[11]), old=num(x[13]), new=num(x[15]), refused=int(x[19]), accounts=int(x[21]))
        got = dict(standing=get(job, 'HEUTE FAELLIG', 0, -2), unpaid=get(job, 'NICHT BEZAHLT', 0, -2), unpaid_pf=get(job, 'NICHT BEZAHLT'), old=get(job, 'ALTER BESTAND'), new=get(job, 'NEUER BESTAND'), refused=get(job, 'ABGELEHNT  '), accounts=get(job, 'KONTEN IM STAMM'))
        wrong = {k: (want[k], got[k]) for k in want if want[k] != got[k]}; bad += bool(wrong)
        print(x[2], 'orders', x[5], 'new total', x[15], '-', 'as expected' if not wrong else f'WRONG (expected, machine) {wrong}', '- statements', get(job, 'AUSZUEGE PRIVATKUNDEN'), 'private')
    else:
        want = [num(x[i]) for i in (3, 5, 7, 9)]; got = [get(job, 'HABENZINSEN'), get(job, 'SOLLZINSEN'), get(job, 'GEBUEHREN'), get(job, 'NEUER BESTAND', 1)]; bad += want != got; print('closing', x[1], got, 'as expected' if want == got else f'WRONG, expected {want}')
if (d / 'soll').exists():
    l = [l for l in part.get('QPRUF', []) if l.startswith('KONTEN VERGLICHEN')]; print(*l); bad += not l or int(l[0].split()[-1].rstrip('.')) != 0 or int(l[0].split()[2]) != sum(1 for _ in open(d / 'soll'))
sys.exit(bool(bad))
