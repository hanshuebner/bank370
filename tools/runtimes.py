#!/usr/bin/env python3
"""The regular runs, one by one: what they move, and how long they would take on a real Model 145 (decision 65).
runtimes.py collect YYYY-MM GIRO-DIR SAVINGS-DIR [LISTING...]   measured quantities of the month into sim/machine/runs.csv (listings: qsich, quab, qausk, lmon, qarch)
runtimes.py estimate [YYYY-MM]                                  low and high time of every run, from sim/machine/devices.csv
Measured: disk accesses, tape blocks, lines, cards, seconds of the emulated machine. Calculated: the time on a real 145. Low: arms stand still and computing overlaps with the disks. High: every access moves the arm and nothing overlaps."""
import collections, csv, datetime, glob, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; RUNS = R / 'sim/machine/runs.csv'
F = ['month', 'when', 'run', 'n', 'steps', 'emulated_s', 'cpu_s', 'disk', 'disk_large', 'disk_800', 'tape_blocks', 'tape_bytes', 'reels', 'cards', 'lines', 'forms', 'note']
NUM = F[3:16]
num = lambda s: int(re.sub(r'\D', '', s) or 0)
sec = lambda t: sum(float(x) * f for x, f in zip(t.split(':'), (3600, 60, 1)))
def steps(path):
    """(job, step, seconds, {unit: accesses}) for every step in a listing of OS/360."""
    job = step = None; out = []
    for l in open(path, encoding='latin-1'):
        m = re.match(r'\f?//(\w+) +JOB ', l)
        if m: job = m[1]
        m = re.search(r'STEP NAME (\w+) +STEP END TIME +([\d:.]+) +PGM START TIME ([\d:.]+)', l)
        if m: a, b = sec(m[3]), sec(m[2]); step = (job, m[1], (b - a) % 86400 if a else 0, collections.Counter()); out.append(step)
        elif step and l.startswith('*'):
            for u, n in re.findall(r'\b0([0-9A-F]{3}) -+ +(\d+)', l): step[3][u] += int(n)
    return out
def row(month, when, run, st, n=1, note='', **more):
    r = dict.fromkeys(NUM, 0); r.update(month=month, when=when, run=run, n=n, steps=len(st) / n, note=note)
    for _, name, s, u in st:
        r['emulated_s'] += s / n
        for k, c in u.items():
            if k[:2] in ('13', '15'): r['disk_large' if name in ('ARCHIV',) and k == '159' or 'archive tape' in run else 'disk'] += c / n
            elif k[:2] in ('48', '58'): r['tape_blocks'] += c / n
    r.update(more); return r
CLOSE, MOVE, ARCH, PRINT = {'ABSCHL', 'ABSAMMEL', 'SORT5', 'WARTET'}, {'UMSATZ'}, {'WEGA', 'ARCHIV'}, {'URSCHR', 'PRIV', 'GESCH', 'SORT3'}
def tapes(month):
    """Blocks and bytes of every tape written in the month, from the reels themselves."""
    for t in csv.DictReader(open(R / 'sim/tapes/catalogue.csv', encoding='utf-8')):
        f = R / f"system/work/tapes/{t['volume']}.het"
        if not t['contents'] or not next((v for k, v in t.items() if re.match(r'\d{4}-', v or '')), '').startswith(month) or not f.exists(): continue
        files = [(int(b), int(x)) for b, x in re.findall(r'Blocks=(\d+), block size min=\d+, max=(\d+)', subprocess.run(['hetmap', '-t', f], capture_output=True, text=True).stdout)]
        yield t['volume'], t['contents'], sum(b for b, _ in files), sum(b * x for b, x in files)
def collect(month, giro, sav, *listings):
    giro, *again = giro.split('+')      # GIRO-DIR+RERUN-DIR: archive, printed lines and computing time from the rerun for the archive (October to December 1975)
    out = []; alls = []; day = {}; ev = collections.defaultdict(list); lines = collections.defaultdict(collections.Counter)
    for d_, w in [(d, w) for d in [giro, *again] for w in sorted(Path(d).glob('w*'))]:
        plan = {'QTAG' + l.split()[1]: l.split() for l in open(w / 'plan') if l.startswith('evening')}; mine = collections.defaultdict(list)
        for j, *s in steps(w / 'list'):
            if j in plan: 
                if s[0] == 'SORTFREI': mine[plan[j][2]] = []        # a job run again counts once
                mine[plan[j][2]].append((j, *s))
        job = None
        for l in open(w / 'list', encoding='latin-1'):
            m = re.match(r'\f?//(\w+) +JOB ', l); job = m[1] if m else job
            m = re.match(r'.?ARCHIV (PRIVAT|GESCH|ABSCHL)\S* +([\d.]+)\s*$', l) or re.match(r'.?AUSZUEGE (PRIVATKUNDEN) +([\d.]+)\s*$', l)
            if m and job in plan: lines[plan[job][2]][m[1]] = num(m[2])
        for d, s in mine.items():
            if d_ == giro and any(x[1] == 'SICH2' and x[2] for x in s): ev[d] = s
            elif d_ != giro and d in ev: ev[d] = ev[d] + [x for x in s if x[1] in ARCH]
            alls.append(sum(x[2] for x in s) if d_ == (again or [giro])[0] else 0)
        day.update({p[2]: int(p[5]) for p in plan.values()})
    cpu = [float(x) for f in sorted(Path((again or [giro])[0]).glob('cpu*')) for x in open(f).read().split()]      # virtual CPU seconds of the guest before and after the month
    rate = (cpu[-1] - cpu[0]) / sum(alls) if len(cpu) == 2 and cpu[1] > cpu[0] else 0
    normal = {d: s for d, s in ev.items() if not any(x[1] in CLOSE for x in s)}; close = {d: s for d, s in ev.items() if d not in normal}; k = len(normal)
    pickl = lambda ss, want: [x for s in ss for x in s if want(x[1])]
    post = lambda n: n not in CLOSE | MOVE | ARCH | PRINT
    worst = max(normal, key=lambda d: day[d]); L = lambda ds, *k: sum(lines[d][x] for d in ds for x in k) / max(1, len(ds))
    out.append(row(month, 'daily', 'current accounts: posting', pickl(normal.values(), post), k, f'average of {k} evenings, {sum(day[d] for d in normal) // k} orders'))
    out.append(row(month, 'daily, busiest', 'current accounts: posting', pickl([normal[worst]], post), 1, f'{worst}, {day[worst]} orders'))
    for run, want in (('current accounts: archive of the statements', ARCH), ('current accounts: movements for the counter', MOVE)):
        s = pickl(normal.values(), lambda n: n in want)
        if s: out.append(row(month, 'daily', run, s, k))
    withl = [d for d in normal if lines[d]['GESCH']]
    if withl: out.append(row(month, 'daily', 'print: statements', [], 1, f'average of {len(withl)} evenings', lines=L(withl, 'PRIVAT', 'GESCH'), forms=L(withl, 'PRIVAT', 'GESCH') * 1.4 / 62))
    for d, s in close.items():
        out.append(row(month, 'quarterly', 'current accounts: posting on the last evening', pickl([s], post), 1, f'{d}, {day[d]} orders'))
        out.append(row(month, 'quarterly', 'current accounts: closing', pickl([s], lambda n: n in CLOSE)))
        m = pickl([s], lambda n: n in MOVE)
        if m: out.append(row(month, 'quarterly', 'current accounts: movements for the counter', m))
        m = pickl([s], lambda n: n in ARCH)
        if m: out.append(row(month, 'quarterly', 'current accounts: archive of the statements', m))
        if lines[d]['ABSCHL']: out.append(row(month, 'quarterly', 'print: settlements and statements', [], lines=L([d], 'ABSCHL', 'PRIVAT', 'GESCH'), forms=L([d], 'ABSCHL', 'PRIVAT', 'GESCH') * 1.4 / 62, note=d))
    names = dict(qsich=('weekly', 'current accounts: Friday or month-end tape'), qarch=('weekly', 'current accounts: archive tape'), quab=('monthly', 'counter: tape with movements'), qausk=('monthly', 'counter: balances'), lmon=('monthly', 'loans: instalments'))
    for f in listings:
        n = Path(f).stem
        if n in names: s = steps(f); out.append(row(month, *names[n], [x for x in s if x[1] != 'PRUEFEN'], reels=1 if n in ('qsich', 'qarch', 'quab') else 0, disk_large=0) if n != 'qarch' else row(month, *names[n], s, reels=1))
    for r in out:
        if r['emulated_s'] and rate: r['cpu_s'] = r['emulated_s'] * rate
    # savings under CMS: computing from "Ready; T=", the disk blocks of 800 bytes from the size of the files
    u = []; cards = []; acc = 0
    for f in sorted(Path(sav).glob(f'{month}-??.out')):
        t = f.read_text(encoding='latin-1'); u.append(sum(float(x) for x in re.findall(r'Ready(?:\(\d+\))?; T=([\d.]+)/[\d.]+', t)) + sum(float(x) for x in re.findall(r'Ready(?:\(\d+\))?; T=([\d.]+)/[\d.]+', (f.with_suffix('.pruef')).read_text(encoding='latin-1')) if f.with_suffix('.pruef').exists()))
        m = re.search(r'NEUER BESTAND +([\d.]+)', t); acc = num(m[1]) if m else acc
        m = re.search(r'TAGESLISTE +([\d.]+) POSTEN', t); cards.append(num(m[1]) if m else 0)
    if u:
        c = sum(cards) / len(cards); blocks = 2 * acc / 10 + 6 * c / 10 + 4 * c * 133 / 800
        r = row(month, 'daily', 'savings: posting', [], len(u), f'{acc} accounts, {len(u)} evenings; disk blocks calculated from the files'); r.update(steps=5, cpu_s=sum(u) / len(u), disk_800=blocks, cards=c * 1.02); out.append(r)
        out.append(row(month, 'daily', 'print: daily lists of the savings accounts', [], lines=c * 1.18, forms=46))
        b = acc / 10 + c / 10; out.append(row(month, 'daily', 'savings: tape', [], tape_blocks=2 * b, tape_bytes=2 * b * 805, disk_800=4 * b, reels=1, steps=3, note='accounts and cards, written, read back, compared; calculated from the files'))
        out.append(row(month, 'monthly', 'print: balance lists of the savings accounts', [], lines=acc / 3 + 550, forms=acc / 166, note='calculated from the accounts')); out.append(row(month, 'monthly', 'savings: balance lists', [], disk_800=acc / 10, steps=1, cpu_s=2, note='computing assumed'))
        if month.endswith('-12'): out.append(row(month, 'yearly', 'savings: interest of the year', [], disk_800=3 * acc / 10, steps=2, cpu_s=1.74, note='computing measured, disk blocks calculated')); 
    for v, what, b, size in tapes(month):
        for key, run, when in (('Savings accounts, Friday', 'savings: Friday tape, whole disk', 'weekly'), ('Savings accounts, month-end', 'savings: month-end tape, whole disk', 'monthly'), ('Savings accounts after', "savings: year-end tape", 'yearly'), ('Orders for the current', 'current accounts: tape with the orders of a week', 'weekly')):
            if what.startswith(key):
                own = [r for r in out if r['run'] == run]; tw = 1 if 'orders' in run else 2
                new = row(month, when, run, [], tape_blocks=tw * b, tape_bytes=tw * size, reels=1, steps=2, note=f'{v}', **({'disk': b} if 'orders' in run else {'disk_800': b + 3 * acc / 10}))
                if own and own[0]['tape_blocks'] < new['tape_blocks']: own[0].update(new)
                elif not own: out.append(new)
        for key, run in (('Current accounts, ', 'Friday or month-end tape'), ('Statements of', 'archive tape'), ('Movements for', 'tape with movements')):
            if what.startswith(key):
                for r in out:
                    if r['run'].endswith(run) and r['run'][:3] in ('cur', 'cou'): r['tape_bytes'] = max(r['tape_bytes'], size * (1 if 'movements' in run else 2)); r['reel'] = 1
    for r in out: r.update({k: f'{r[k]:.1f}'.rstrip('0').rstrip('.') for k in NUM}); r.pop('reel', None)
    old = [r for r in csv.DictReader(open(RUNS, encoding='utf-8')) if r['month'] != month] if RUNS.exists() else []
    with open(RUNS, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, F, lineterminator='\n'); w.writeheader(); w.writerows(sorted(old + out, key=lambda r: r['month']))
    print(f'{len(out)} runs of {month} in sim/machine/runs.csv, {rate:.2f} s computing for each second of the emulated machine')
D = {}
def devices():
    for r in csv.DictReader(open(R / 'sim/machine/devices.csv', encoding='utf-8')): D[r['what']] = float(r['low']), float(r['high'])
    return D
def minutes(r, vm=True):
    """(low, high) minutes of one run on a real 145, and the share of computing, disk, tape."""
    devices(); g = {k: float(r[k] or 0) for k in NUM}; res = []
    for i in (0, 1):
        cpu = g['cpu_s'] * D['emulated machine'][i] / D['real Model 145'][i] * (D['computing under VM'][i] if vm else 1)
        disk = (g['disk'] * D['disk 3330: one block of 6000-6400 bytes'][i] + g['disk_large'] * D['disk 3330: one block of 13024 bytes'][i] + g['disk_800'] * D['disk 3330: one CMS block of 800 bytes'][i]) / 1000
        tape = g['tape_bytes'] / D['tape 3420 model 5: transfer at 1600 bpi'][i] + g['tape_blocks'] * D['tape 3420: gap between blocks'][i] / 1000
        cards = g['cards'] / D['card reader 2540'][i] * 60; hand = g['reels'] * D['tape: mount and take down one reel'][i] * 60 + g['steps'] * D['starting a job step'][i]
        machine = max(cpu, disk, tape, cards) if i == 0 else cpu + max(disk, tape) + cards
        prt = g['lines'] / D['printer 1403-N1'][i] * 60 + g['forms'] * D['printer: one skip to a new form'][i]
        res.append(((machine + hand + prt) / 60, cpu / 60, disk / 60, tape / 60))
    return res
def feet(r): return (float(r['tape_bytes']) / 1600 + float(r['tape_blocks']) * .6) / 12
def estimate(month=None):
    rows = list(csv.DictReader(open(RUNS, encoding='utf-8'))); month = month or max(r['month'] for r in rows); last = None
    for r in [r for r in rows if r['month'] == month]:
        (a, ca, da, ta), (b, cb, db, tb) = minutes(r); print(f"{r['when']:15}{r['run'][:52]:53}{a:6.1f} -{b:6.1f} min   computing {ca:5.1f}-{cb:5.1f}  disk {da:5.1f}-{db:5.1f}  tape {ta:4.1f}-{tb:4.1f}  lines {r['lines']}")
STAGES = ('1975-12', 'today'), ('1976-05', 'with loans (May 1976)'), ('1976-06', 'with checks and blocks (June 1976)'), ('1976-09', 'all counters (September to November 1976)'), ('1976-12', 'with the general ledger (end of 1976)'), ('1977-12', 'growth to the end of 1977')
def nights(month=None, quiet=False):
    """The five kinds of night, machine and printer apart, for today and every stage of scenarios.csv; written to sim/machine/nights-145.csv."""
    devices(); rows = list(csv.DictReader(open(RUNS, encoding='utf-8'))); month = month or max(r['month'] for r in rows if r['when'] == 'quarterly'); S = list(csv.DictReader(open(R / 'sim/machine/scenarios.csv', encoding='utf-8')))
    def get(run, when, m=month):
        hit = [r for r in rows if r['run'].startswith(run) and r['when'] == when and r['month'] == m]
        return hit[0] if hit else None
    busy = max((r for r in rows if r['when'] == 'daily, busiest'), key=lambda r: float(r['disk']))
    if not float(busy['cpu_s'] or 0): d = get('current accounts: posting', 'daily'); busy = {**busy, 'cpu_s': float(d['cpu_s']) * float(busy['disk']) / float(d['disk'])}
    day = [get('savings: posting', 'daily'), get('current accounts: archive', 'daily'), get('current accounts: movements', 'daily'), get('print: daily', 'daily')]
    post, st, tape = get('current accounts: posting', 'daily'), get('print: statements', 'daily'), get('savings: tape', 'daily')
    week = [get('current accounts: Friday', 'weekly'), get('current accounts: archive tape', 'weekly'), get('current accounts: tape with the orders', 'weekly')]
    monthly = [r for r in rows if r['when'] == 'monthly' and r['month'] == month]
    q = [r for r in rows if r['when'] == 'quarterly' and r['month'] == month]; y = [r for r in rows if r['when'] == 'yearly' and r['month'] == month]
    N = dict(normal=day + [post, st, tape], friday=day + [post, st, get('savings: Friday', 'weekly')] + week, month=day + [busy, st] + week + monthly, quarter=[day[0], day[3]] + q + week + monthly, year=[day[0], day[3]] + q + week + monthly + y)
    names = dict(normal='ordinary evening', friday='Friday', month="month's end", quarter="quarter's end", year='31 December'); out = []
    for k, (upto, label) in enumerate(STAGES):
        grow = [1.0, 1.0]
        for s in S:
            if s['what'] == 'factor' and s['stage'] <= upto: grow = [grow[0] * float(s['low']), grow[1] * float(s['high'])]
        for n, runs in N.items():
            m, p, big, re_ = [0, 0], [0, 0], [], [0, 0]
            add = [s for s in S if s['stage'] <= upto and s['what'] != 'factor' and (s['nights'] == 'all' or n in s['nights'].split())]; extra = {}
            for s in add:
                for i, c in enumerate(('low', 'high')): e = extra.setdefault(s['run'], [dict.fromkeys(NUM, 0) | {'steps': 1}, dict.fromkeys(NUM, 0) | {'steps': 1}]); e[i][s['what']] = float(s[c])
            for r in [(x['run'], (x, x)) for x in runs if x] + list(extra.items()):
                pr = r[0].startswith('print'); v = [minutes(r[1][i])[i][0] * grow[i] for i in (0, 1)]; big.append((v[1], r[0]))
                for i in (0, 1): (p if pr else m)[i] += v[i]
                if r[0].startswith('current accounts') and 'tape' not in r[0]: re_ = [re_[i] + v[i] for i in (0, 1)]      # one job: posting, closing, movements, archive; every run can be repeated by itself
            out.append(dict(stage=label, night=names[n], machine_low=round(m[0]), machine_high=round(m[1]), again_low=round(re_[0]), again_high=round(re_[1]), printer_low=round(p[0]), printer_high=round(p[1]), longest='; '.join(f'{b} {a:.0f}' for a, b in sorted(big, reverse=True)[:3])))
    with open(R / 'sim/machine/nights-145.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, out[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(out)
    h = lambda x: f'{x // 60}:{x % 60:02d}'; at = lambda x: f'{(19 * 60 + x) // 60 % 24}:{(19 * 60 + x) % 60:02d}'
    for o in out: a, b = o['machine_low'], o['machine_high']; print(f"{o['stage'][:36]:37}{o['night']:17} machine {h(a):>5}-{h(b):>5} ends {at(a):>5}-{at(b):>5}  with the longest job twice {at(a + o['again_low']):>5}-{at(b + o['again_high']):>5}  all twice {at(2 * a):>5}-{at(2 * b):>5}  {'LATE' if b > 300 else '':5}{'JOB AGAIN LATE' if b + o['again_high'] > 600 else 'ALL AGAIN LATE' if 2 * b > 600 else '':15} if one printer did it all (there are three) {h(o['printer_low']):>5}-{h(o['printer_high']):>5}")
    print()
    for r in csv.DictReader(open(R / 'sim/tapes/catalogue.csv', encoding='utf-8')): pass
    for r in rows:
        if r['month'] == month and float(r['tape_blocks'] or 0) and float(r['reels'] or 0): f = feet(r) / (1 if 'orders' in r['run'] or 'movements' in r['run'] else 2); print(f"reel: {r['run'][:52]:53}{f:6.0f} of 2400 feet")
if __name__ == '__main__': dict(collect=collect, estimate=estimate, nights=nights)[sys.argv[1]](*sys.argv[2:])
