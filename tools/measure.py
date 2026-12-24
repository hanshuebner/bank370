#!/usr/bin/env python3
"""Once a month (decision 60): run times, disks and storage. Usage: measure.py YYYY-MM SAVINGS-DIR GIRO-DIR [LISTING of job qplatz]
Writes the month's lines in sim/machine/measurements.csv. Times are seconds on our emulated machine, which is much faster than a real Model 145: they show the growth, not the hours."""
import csv, re, sys
from pathlib import Path
month, sav, giro = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); out = []; put = lambda what, value, unit, note='': out.append(dict(month=month, what=what, value=value, unit=unit, note=note))
sec = lambda t: sum(float(x) * f for x, f in zip(t.split(':'), (3600, 60, 1)))
runs, room, orders = {}, 0, {}
for w in sorted(giro.glob('w*')):
    days = {'QTAG' + l.split()[1]: l.split() for l in open(w / 'plan') if l.startswith('evening')}; job = None
    for l in open(w / 'list', encoding='latin-1'):
        m = re.match(r'[\f]?//(\w+) +JOB ', l)
        if m: job = m[1]; runs.pop(days[job][2], None) if job in days else None      # a job that was run again counts once
        m = re.search(r'STEP NAME (\w+) +STEP END TIME +([\d:.]+) +PGM START TIME ([\d:.]+) +MAIN STORAGE -+ *(\d+)K', l)
        if m and job in days and sec(m[3]): d = days[job][2]; a, b = runs.get(d, (1e9, 0)); runs[d] = min(a, sec(m[3])), max(b, sec(m[2])); room = max(room, int(m[4])); orders[d] = int(days[job][5])
t = {d: b - a for d, (a, b) in runs.items() if b - a >= 2}      # less: the clock was paused by the director, nothing was measured
if t: worst = max(t, key=t.get); put('current accounts, evening, average', f'{sum(t.values()) / len(t):.1f}', 's', f'{len(t)} evenings'); put('current accounts, longest evening', f'{t[worst]:.1f}', 's', f'{worst}, {orders[worst]} orders'); put('current accounts, largest step', room, 'KB', 'storage for one program step')
u = []
for f in sorted(sav.glob(f'{month}-??.out')):
    v = [float(x) for x in re.findall(r'Ready(?:\(\d+\))?; T=[\d.]+/([\d.]+)', f.read_text(encoding='latin-1'))]; u.append(sum(v))
if u: put('savings, evening, average', f'{sum(u) / len(u):.1f}', 's CPU', f'{len(u)} evenings'); put('savings, longest evening', f'{max(u):.1f}', 's CPU')
if len(sys.argv) > 4:
    text = open(sys.argv[4], encoding='latin-1').read(); vol = None
    for l in text.splitlines():
        m = re.search(r'VOL(?:UME)?\D*\b(BANK\d\d|WORK\d\d)\b', l); vol = m[1] if m else vol
        m = re.search(r'(\d+) +EMPTY CYLINDER', l)
        if m and vol: put(f'pack {vol}, used', 404 - int(m[1]), 'cylinders of 404'); vol = None
p = Path(__file__).resolve().parent.parent / 'sim/machine/measurements.csv'; old = [r for r in csv.DictReader(open(p, encoding='utf-8')) if r['month'] != month] if p.exists() else []
with open(p, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, ['month', 'what', 'value', 'unit', 'note'], lineterminator='\n'); w.writeheader(); w.writerows(sorted(old, key=lambda r: r['month']) + out)
for r in out: print(*r.values())
# every regular run by itself, with quarter's and year's runs on lines of their own (decision 65): sim/machine/runs.csv
if len(sys.argv) > 4:
    import runtimes
    runtimes.collect(month, str(giro), str(sav), *(str(f) for f in (Path(sys.argv[4]).parent / f'{n}.txt' for n in ('qsich', 'qarch', 'quab', 'qausk', 'lmon')) if f.exists()))
