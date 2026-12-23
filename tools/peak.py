#!/usr/bin/env python3
"""The busiest hour at the counters (decision 61, step 1a): peak.py EVENINGS-DIR SAVINGS-DIR [...]. Directories of evenings.py and parallel.py for the same months, in pairs.
Counted from the simulation's vouchers: postings that a customer brings to a counter, by branch and day. Assumed (marked below): which share comes in the busiest hour,
how many inquiries go with it, and that current accounts are served at the branch that keeps them."""
import collections, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from books import *
HOUR = 0.22      # assumed: share of a day's customers in the busiest hour, of 6.5 hours open
PEAKDAY = 0.28   # assumed: the same on the busiest days, when wages have come
ASK = dict(P=0.5, B=0.3, S=0.2)        # assumed: inquiries beside each posting: balance before paying out, questions
ALONE = 0.15     # assumed: inquiries without a posting, as a share of all postings
AT_COUNTER = {1: 1.0, 7: 1.0, 13: 1.0}      # cash in, cash out, cash checks. Transfers and checks handed in wait for the evening
if 'ALL' in os.environ: AT_COUNTER.update({5: 1.0, 8: 0.6})      # ALL=1: also checks handed in, and (assumed) 6 of 10 transfer forms
num = {x['new_number']: x['account'] for x in read(BANK / 'new-numbers.csv')}; acc = accounts()
name = {o['office']: o['name'] for o in read(BANK / 'offices.csv')}
off = {n: acc[a]['office'] for n, a in num.items()}; kind = {n: acc[a]['product'][1] for n, a in num.items()}
day = collections.defaultdict(collections.Counter)      # (date, office) -> postings by kind of business
def add(date, n, what, w=1.0): day[date, off[n]][what] += w
for g, p in zip(sys.argv[1::2], sys.argv[2::2]):
    for w in sorted(Path(g).glob('w*')):
        for e in (l.split() for l in open(w / 'plan')):
            if e[0] != 'evening': continue
            for l in open(w / f'auftrag{e[1]}'):
                a = int(l[8:10]); n = l[10:18].strip() or l[18:26].strip()
                if a in AT_COUNTER and n in off and int(l[:8]) < 50000000: add(e[2], n, kind[n], AT_COUNTER[a])
    for f in sorted(Path(p).glob('????-??-??-gut.deck')) or []:
        for l in open(f):
            if l[:8].isdigit() and l[:8] in off: add(f.name[:10], l[:8], 'S')
days = sorted({d for d, _ in day}); offices = sorted({o for _, o in day}); mean = {o: sum(sum(day[d, o].values()) for d in days) / len(days) for o in offices}
tellers = collections.Counter(x['office'] for x in read(ROOT / 'sim/people/staff.csv') if x['role'] == 'Teller')
TELLER = 40      # assumed: customers one teller can serve in an hour (90 seconds each); more people wait or come another day
HOLD = 20        # assumed: seconds a screen is taken by one transaction, typing and answer
def hour(c, share):
    """postings and inquiries of an hour, before and after the limit set by the tellers' hands"""
    n = sum(c.values()) * share; ask = sum(c[t] * ASK[t] for t in c) * share + n * ALONE; return n, ask
def average(o): return {t: sum(day[d, o][t] for d in days) / len(days) for t in ASK}
print(f'{len(days)} days, {days[0]} to {days[-1]}. Per hour; screens in use: at {HOLD} seconds each')
print(f"{'branch':16}{'tellers':>8}{'day':>7} |{'postings':>9}{'inquiries':>10}{'screens':>8} |{'worst day':>10}{'':>12}{'wanted/h':>9}{'served/h':>9}{'screens':>8}"); T = [0] * 5
for o in offices:
    a, q = hour(average(o), HOUR); d = max(days, key=lambda d: sum(day[d, o].values())); b, r = hour(day[d, o], PEAKDAY); s = min(b, tellers[o] * TELLER); u = r * s / b
    print(f"{name[o]:16}{tellers[o]:8}{mean[o]:7.0f} |{a:9.0f}{q:10.0f}{(a + q) * HOLD / 3600:8.1f} |{d:>12}{sum(day[d, o].values()):10.0f}{b:9.0f}{s:9.0f}{(s + u) * HOLD / 3600:8.1f}")
    for i, x in enumerate((a, q, b, s, u)): T[i] += x
print(f"{'BANK':16}{sum(tellers.values()):8}{sum(mean.values()):7.0f} |{T[0]:9.0f}{T[1]:10.0f}{(T[0] + T[1]) * HOLD / 3600:8.1f} |{'':22}{T[2]:9.0f}{T[3]:9.0f}{(T[3] + T[4]) * HOLD / 3600:8.1f}")
print(f'on the machine: {(T[0] + T[1]) / 3600:.2f} transactions a second in the busiest hour of an ordinary day, {(T[3] + T[4]) / 3600:.2f} on the worst day')
