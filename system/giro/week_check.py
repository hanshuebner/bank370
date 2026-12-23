#!/usr/bin/env python3
"""Compare the listing of a week's jobs with the plan of evenings.py. Usage: week_check.py WEEK-DIRECTORY [first]"""
import os, re, sys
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
def total(job):
    """old balance, money in, money out, as GIROBUCH prints them; None when its own check failed"""
    a, b, c, z = get(job, 'ALTER BESTAND'), get(job, 'BUCHUNGEN, EIN'), get(job, 'AUSZUEGE, AUS'), get(job, 'DIFFERENZ'); return None if None in (a, b, c) or z != 0 else a + b - c
def saved(job):
    """0 when the last step, the copy that makes the evening valid, has run without an error"""
    l = part.get(job, []); i = next((i for i, x in enumerate(l) if x.startswith('IEF373I STEP /SICH2')), 0); return next((int(x.split()[-1]) for x in reversed(l[:i]) if 'COND CODE' in x), 99) if i else 99
stand = max((m[1] for l in lines for m in [re.search(r'DER STAMM STEHT AUF DEM ABEND (\d{6})', l)] if m), default='')     # a refused job says how far the master file is
posted = lambda n, day: saved('QTAG' + n) == 0 or day[2:].replace('-', '') <= stand
if len(sys.argv) > 2:       # the first evening that is not valid; 0 when all are
    print(next((l.split()[1] for l in open(d / 'plan') if l.startswith('evening') and not posted(*l.split()[1:3])), 0)); sys.exit()
bad = 0
for l in open(d / 'plan'):
    x = l.split()
    if x[0] == 'evening':
        if saved('QTAG' + x[1]) != 0 and posted(x[1], x[2]): print(x[2], 'orders', x[5], 'new total', x[15], '- posted, its listing is lost'); continue
        job = 'QTAG' + x[1]; want = dict(standing=int(x[7]), unpaid=int(x[10]), unpaid_pf=num(x[11]), old=num(x[13]), new=num(x[15]), refused=int(x[19]), accounts=int(x[21]), saved=0, statements_wrong=0)
        got = dict(standing=get(job, 'HEUTE FAELLIG', 0, -2), unpaid=get(job, 'NICHT BEZAHLT', 0, -2), unpaid_pf=get(job, 'NICHT BEZAHLT'), old=get(job, 'ALTER BESTAND'), new=total(job), refused=get(job, 'ABGELEHNT  '), accounts=get(job, 'KONTEN IM STAMM'), saved=saved(job), statements_wrong=get(job, 'AUSZUEGE FALSCH'))
        if x[2] >= '1975-11' and not os.environ.get('NACHLAUF'): want['movements_wrong'] = 0; got['movements_wrong'] = get(job, 'UMSAETZE FALSCH')
        if x[2] >= '1976' or os.environ.get('NACHLAUF'): want['archive'] = get(job, 'ZEILEN  '), True; got['archive'] = get(job, 'ARCHIV PRIVATKUNDEN'), bool(get(job, 'ARCHIV GESCH.KUNDEN'))      # every line printed is in the archive
        if x[2] >= '1976-02' and not os.environ.get('NACHLAUF'): want['morning'] = int(x[10]), num(x[11]), int(x[10]); got['morning'] = get(job, 'MORGENLISTE  ', 0, 1), get(job, 'MORGENLISTE  '), (get(job, 'MORGENLISTE GEDRUCKT') or 0) + (get(job, 'AM SCHALTER ABGELEHNT') or 0)      # every unpaid item is on the list of a branch, or was refused at the counter already
        if len(x) > 25: v = dict(zip(x[25::2], map(int, x[26::2]))); want['blocks'] = v['blocked'], v['receiver'], v['stopped']; got['blocks'] = get(job, 'KONTO GESPERRT'), get(job, 'EMPF. GESPERRT'), get(job, 'SCHECK GESPERRT')
        wrong = {k: (want[k], got[k]) for k in want if want[k] != got[k]}; bad += bool(wrong)
        print(x[2], 'orders', x[5], 'new total', x[15], '-', 'as expected' if not wrong else f'WRONG (expected, machine) {wrong}', '- statements', get(job, 'AUSZUEGE PRIVATKUNDEN'), 'private')
    elif x[0] == 'conversion':
        l = next((l.split() for l in part.get('WLAD', []) if l.startswith('KONTEN ')), None); print('conversion', x[1], *(l or [])); bad += not l or int(l[1]) != int(x[3])
    else:
        want = [num(x[i]) for i in (3, 5, 7, 9)]; got = [get(job, 'HABENZINSEN'), get(job, 'SOLLZINSEN'), get(job, 'GEBUEHREN'), get(job, 'NEUER BESTAND')]; bad += want != got; print('closing', x[1], got, 'as expected' if want == got else f'WRONG, expected {want}')
if (d / 'soll').exists():
    l = [l for l in part.get('QPRUF', []) if l.startswith('KONTEN VERGLICHEN')]; print(*l); bad += not l or int(l[0].split()[-1].rstrip('.')) != 0 or int(l[0].split()[2]) != sum(1 for _ in open(d / 'soll'))
sys.exit(bool(bad))
