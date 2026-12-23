#!/usr/bin/env python3
"""Response times at the counters on a real Model 145 (decision 61, step 1b): response.py [TRANSACTIONS-PER-SECOND ...]
A small simulation: customers come at random, their messages wait for the branch line, the processor, the disk arm and the line again. Everything that is not published is marked A (assumed)
and has a low and a high value; the truth lies between. Disk and processor from sim/machine/devices.csv. Two ways to find an account: 'today' looks through the file by halving, as the
counter program does; 'keyed' has the index in storage and reads one block, as the new screen monitor is planned."""
import csv, heapq, random, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; dev = {r['what']: r for r in csv.DictReader(open(R / 'sim/machine/devices.csv', encoding='utf-8'))}
def D(what, end): return float(dev[what][end])
SPEED = 4800                                      # A: bits a second on a leased line, not ordered yet; main() also shows 2400
POLL = dict(low=.15, high=.5)                     # A: until the line asks this screen, and turning the line round, both ways together
IN, OUT = dict(low=60, high=120), dict(low=700, high=1200)      # characters of a message in, of a screen out: 24 by 80 with the blanks skipped (our forms), high: hardly skipped
SHORT = dict(low=250, high=450)                   # A: only the fields that change; the form stays on the screen
LINES = 0, 1, 2, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 5             # branches in the order of offices.csv on the five lines planned (system/config/machine.conf); 0: Marktplatz, by cable in the building
SHARE = 356, 360, 363, 238, 244, 237, 230, 237, 235, 176, 167, 171, 171, 172, 168      # postings and inquiries in the busiest hour (papers/1975-12-19-busiest-hour.md)
# instructions for one transaction, VM and the control program included. today, inquiry: M, 981 inquiries on 2 February 1976 at the counter program: 60,000 to 135,000 (2.0 to 3.1 thousandths of
# a second on the emulated machine at 30 to 44 million a second) and 30 disk accesses each. All others C from it: fewer accesses need less, a posting has more to write
INSTR = dict(today=dict(ask=(60e3, 135e3), post=(80e3, 180e3)), keyed=dict(ask=(35e3, 90e3), post=(60e3, 160e3)))
READS = dict(today=dict(ask=30, post=36), keyed=dict(ask=3, post=6))            # keyed, inquiry: index block, account, record of inquiries; posting: also write the account, journal twice
ASKS = .35                                        # share of inquiries
def run(rate, end, way, speed=SPEED, short=False, seconds=7200, seed=1976):
    """9 of 10 answers, and the longest, for inquiries and postings"""
    r = random.Random(seed); mips = D('real Model 145', end) * 1e6; disk = D('disk 3330: one block of 6000-6400 bytes', end) / 1000
    free = {('line', i): 0 for i in range(6)} | {'cpu': 0, 'disk0': 0, 'disk1': 0}; q = []; t = 0; n = 0; out = dict(ask=[], post=[]); busy = dict.fromkeys(free, 0)
    while (t := t + r.expovariate(rate)) < seconds:
        k = 'ask' if r.random() < ASKS else 'post'; l = LINES[r.choices(range(15), SHARE)[0]]; acc = READS[way][k]; d = f'disk{r.randrange(2)}' if way == 'keyed' else 'disk0'; c = INSTR[way][k][end == 'high'] / mips / (acc + 1)
        way1 = lambda chars: chars * 8 / speed + POLL[end] / 2 if l else chars / 100e3      # A: by cable
        steps = [(('line', l), way1(IN[end]))] + [s for _ in range(acc) for s in (('cpu', c), (d, disk * r.uniform(.8, 1.2)))] + [('cpu', c), (('line', l), way1(SHORT[end] if short else OUT[end]))]
        n += 1; heapq.heappush(q, (t, n, 0, t, k, steps))
    while q:
        t, m, i, start, k, steps = heapq.heappop(q); what, need = steps[i]; s = max(t, free[what]); free[what] = s + need; busy[what] += need
        if i + 1 < len(steps): heapq.heappush(q, (s + need, m, i + 1, start, k, steps))
        else: out[k].append(s + need - start)
    p = lambda l, x: sorted(l)[int(len(l) * x)]; last = seconds
    return {k: (p(v, .5), p(v, .9), max(v)) for k, v in out.items()}, {str(b if isinstance(b, str) else 'line'): max(busy[x] for x in busy if (x if isinstance(x, str) else x[0]) == (b if isinstance(b, str) else b[0])) / last for b in busy}
if __name__ == '__main__':
    print(f"{'per s':>6} {'way':6} {'text':5} {'end':5}{'line':>5}| inquiry: half, 9 of 10, longest | posting: half, 9 of 10, longest | busy: line, processor, disk")
    for rate in [float(x) for x in sys.argv[1:]] or [1.0, 1.14, 2.0]:
        for way, end, speed, short in [(w, e, 4800, False) for w in READS for e in ('low', 'high')] + [('keyed', e, 2400, False) for e in ('low', 'high')] + [('keyed', e, s, True) for s in (4800, 9600) for e in ('low', 'high')]:
            o, b = run(rate, end, way, speed, short); f = lambda x: ' '.join(f'{v:7.1f}' if v < 999 else '  never' for v in x)
            print(f"{rate:6.2f} {way:6} {'short' if short else 'full':5} {end:5}{speed:5}|{f(o['ask'])}{'':9}|{f(o['post'])}{'':9}|{b['line']:6.0%} {b['cpu']:6.0%} {max(b['disk0'], b['disk1']):6.0%}")
