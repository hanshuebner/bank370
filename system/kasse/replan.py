#!/usr/bin/env python3
"""Any day of a month whose books are closed can become a day played at the counters, also in the middle of the month (system/run-month.sh).
replan.py YYYY-MM GIRO-DIR SAVINGS-DIR list FROM      the tapes from week FROM on: number, first day, last day, 1 if the day is played
replan.py YYYY-MM GIRO-DIR SAVINGS-DIR play DAY FROM  DAY is played: the day goes into sim/bank/played-days.csv, orders and cards are written anew; what is posted already (before week FROM) must come out the same"""
import shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent; month, g, p, what, *a = sys.argv[1:]; g, p = Path(g), Path(p); days = lambda w: [l.split()[2] for l in open(w / 'plan') if l.startswith('evening')]
INPUT = ('plan', 'kasse', 'soll', 'dauer'); orders = lambda f: f.name in INPUT or f.name.rstrip('0123456789') in ('auftrag', 'aender', 'sperre')
if what == 'list':
    n = int(a[0])
    while (g / f'w{n}/plan').exists(): d = days(g / f'w{n}'); print(n, d[0], d[-1], int((g / f'w{n}/kasse').exists())); n += 1
    sys.exit()
day, start = a[0], int(a[1]); f = ROOT / 'sim/bank/played-days.csv'; old = f.read_text() if f.exists() else 'date\n'; assert day[:7] == month
if (p / f'{day}.kasse').exists(): sys.exit()
f.write_text(old + day + '\n'); G, P = g.with_name(g.name + '.new'), p.with_name(p.name + '.new')
try:
    for x in (G, P): shutil.rmtree(x, ignore_errors=True)
    run = [subprocess.Popen([sys.executable, ROOT / s, month, x], stdout=subprocess.DEVNULL) for s, x in (('system/savings/parallel.py', P), ('system/giro/evenings.py', G))]; assert not any([x.wait() for x in run]), 'no new plan'
    done = [d for n in range(1, start) for d in days(g / f'w{n}')]
    for n in range(1, start):
        for x in filter(orders, (g / f'w{n}').iterdir()): assert x.read_bytes() == (G / f'w{n}' / x.name).read_bytes(), f'{x} would change, and it is posted'
    for x in p.iterdir():
        if x.name[:10] in done and x.suffix in ('.deck', '.kasse') and x.name[10:] in ('.deck', '-gut.deck', '.kasse'): assert x.read_bytes() == (P / x.name).read_bytes(), f'{x} would change, and it is posted'
    assert day in {d for n in range(start, 99) if (G / f'w{n}').exists() for d in days(G / f'w{n}')}, f'{day} is posted already'
except BaseException: f.write_text(old); raise
n = start
while (g / f'w{n}').exists(): shutil.rmtree(g / f'w{n}'); n += 1
n = start
while (G / f'w{n}').exists(): (G / f'w{n}').rename(g / f'w{n}'); n += 1
for x in P.iterdir(): x.name[:10] in done or shutil.move(x, p / x.name)
shutil.rmtree(G); shutil.rmtree(P); print(day, 'is played at the counters')
