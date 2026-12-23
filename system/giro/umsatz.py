#!/usr/bin/env python3
"""The last movements of every current account as GIROUMS must write them, worked out from the cards of evenings.py by the rule of GIRODISP.
Usage: umsatz.py YYYY-MM EVENINGS-DIR OUT-DIR [PREVIOUS-OUT-DIR]. OUT-DIR gets priv and ges, the two files byte for byte (EBCDIC, packed), as they stand after the month.
umsatz.py compare DIR PRIV GES: compares them with what the machine wrote."""
import collections, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import *
HEAD, SLOT = 24, 16; MAX = {'P': 24, 'B': 64}
def packed(v, digits): s = f'{abs(v):0{digits + (digits + 1) % 2}d}' + ('D' if v < 0 else 'C'); return bytes.fromhex(s)
def record(n, day, saldo, slots, kind):
    b = n.encode('cp037') + day.encode('cp037') + packed(saldo, 13) + packed(len(slots), 3) + b'\0'
    return (b + b''.join(packed(d, 5) + packed(a, 3) + packed(v, 9) + packed(p, 11) for d, a, v, p in slots)).ljust(HEAD + SLOT * MAX[kind], b'\0')
def split(f, kind):
    n = HEAD + SLOT * MAX[kind]; b = Path(f).read_bytes(); assert len(b) % n == 0, (f, len(b)); return {b[i:i + 8].decode('cp037'): b[i:i + n] for i in range(0, len(b), n)}
def unpack(b): s = b.hex(); return int(s[:-1]) * (-1 if s[-1] == 'd' else 1)
def read_record(b):
    n = unpack(b[21:23]); return b[8:14].decode('cp037'), unpack(b[14:21]), [(unpack(b[i:i + 3]), unpack(b[i + 3:i + 5]), unpack(b[i + 5:i + 10]), unpack(b[i + 10:i + 16])) for i in range(HEAD, HEAD + SLOT * n, SLOT)]
if sys.argv[1] == 'compare':
    d = Path(sys.argv[2]); bad = 0
    for kind, f, g in (('P', d / 'priv', sys.argv[3]), ('B', d / 'ges', sys.argv[4])):
        a, b = split(f, kind), split(g, kind); wrong = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]; bad += len(wrong); print(f.name, len(a), 'expected', len(b), 'from the machine', len(wrong), 'different', sorted(wrong)[:4])
        for k in sorted(wrong)[:2]: print('  want', read_record(a[k]) if k in a else None, '\n  got ', read_record(b[k]) if k in b else None)
    sys.exit(bool(bad))
if sys.argv[1] == 'tape':                     # umsatz.py tape OUT.aws DIR: priv and ges as two files without labels, for job ulad
    import struct
    prev, o = 0, bytearray()
    def block(data, mark=False):
        global prev
        o.extend(struct.pack('<HHBB', len(data), prev, 0x40 if mark else 0xA0, 0)); o.extend(data); prev = len(data)
    for f, n in (('priv', 6120), ('ges', 6288)):
        b = (Path(sys.argv[3]) / f).read_bytes()
        for i in range(0, len(b), n): block(b[i:i + n])
        block(b'', True)
    block(b'', True); Path(sys.argv[2]).write_bytes(o); sys.exit()
month, eve, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True); prev = [m for m in months() if m.stem < month][-1]
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; acc = accounts(); base = {x['account']: int(x['closing_pf']) for x in read(prev)}; gone = {x['account'] for x in read(BANK / 'closures.csv') if x['month'] < month}
live = [k for k in base if k in acc and acc[k]['product'] in ('GP', 'GB') and k not in gone]; bal = {num[k]: base[k] for k in live}; lim = {num[k]: int(acc[k]['limit_pf'] or 0) for k in live}; art = {num[k]: acc[k]['product'][1] for k in live}
hist, last = {}, {}
if len(sys.argv) > 4:
    for kind, f in (('P', 'priv'), ('B', 'ges')):
        for n, b in split(Path(sys.argv[4]) / f, kind).items():
            if n in bal: last[n], saldo, hist[n] = read_record(b); assert saldo == bal[n], (n, saldo, bal[n])
standing = collections.defaultdict(list)
for l in open(eve / 'w1/dauer'): standing[int(l[29:31])].append((l[:8], l[10:18].strip(), int(l[18:29])))
closing = {}; marked = set(); count = 0
if int(month[5:]) % 3 == 0: closing = {num[x['account']]: int(x['interest_paid_pf']) - int(x['interest_charged_pf']) - int(x['fees_pf']) for x in read(BANK / f'closings/{month[:4]}-Q{int(month[5:]) // 3}.csv')}
for w in sorted(eve.glob('w*')):
    lines = [l.split() for l in open(w / 'plan')]
    for i, e in enumerate((l for l in lines if l[0] == 'evening'), 1):
        if e[2] > os.environ.get('UNTIL', '9'): break          # UNTIL=YYYY-MM-DD: the state after an earlier evening, for tests
        d = dt.date.fromisoformat(e[2]); day = f'{d:%d%m%y}'; mmtt = d.month * 100 + d.day
        for l in open(w / f'aender{i}'):
            n = l[:8]
            if l[8] == 'N': bal[n] = 0; art[n] = l[11]; lim[n] = int(l[42:53])
            elif l[8] == 'S': marked.add(n)
        part = collections.defaultdict(list); credit = collections.defaultdict(list)
        f = w / f'sperre{i}'; deck = [(l[:8], l[8], l[9:17], l[17:25]) for l in open(f)] if f.exists() else []; whole = {x[0] for x in deck if x[1] == 'K'}; debit = {x[0] for x in deck if x[1] == 'D'}
        def held(n, a, s, h, must, no):      # decision 64, the same rule as in zweit.py
            if must == 'F' or a in (17, 20, 22): return False
            return n in whole or h in whole or s in debit and not (a == 11 and must == 'J') or bool(no) and any(x[0] == s and x[1] == 'S' and x[2] <= no <= x[3] for x in deck)
        kept = 0
        for l in open(w / f'auftrag{i}'):
            v, a, s, h, pf, must = int(l[:8]), int(l[8:10]), l[10:18].strip(), l[18:26].strip(), int(l[26:37]), l[37]
            if held(s or h, a, s, h if s else '', must, l[38:46].strip()): kept += 1; continue
            part[s or h].append(('1' if not s else '3' if must == 'N' else '2', v, a, h if s else '', pf))
        if 'journal' in e:      # a day at the counters (system/kasse/week.sh): its postings come from the journal, numbered 9 and the line of the journal
            sys.path.insert(1, str(Path(__file__).resolve().parents[1] / 'kasse')); from evening_check import journal, unsigned
            for x in journal(eve.parent / f'day-{e[2]}'):
                if x[25] in '+-' and x[83] == 'G': part[x[26:34]].append(('1' if x[25] == '+' else '2', 90000000 + int(x[6:13]), 1 if x[25] == '+' else 13 if x[34:42].strip() else 7, '', unsigned(x[42:53])))
        for b, (s, h, pf) in enumerate(standing[d.day], 50000001):
            if held(s, 9, s, h, 'N', ''): kept += 1; continue
            part[s].append(('3', b, 9, h, pf))
        posts = collections.defaultdict(list); unpaid = 0
        for n, orders in part.items():
            now = bal[n]
            for stufe, v, a, h, pf in sorted(orders):
                if stufe == '3' and now - pf < -lim[n]: unpaid += 1; continue
                x = pf if stufe == '1' else -pf; now += x; posts[n].append((stufe, v, a, x))
                if h and stufe != '1': posts[h].append(('4', v, a, pf))
        if unpaid + kept != int(e[10]): sys.exit(f'{day}: unpaid {unpaid}, held {kept}, planned {e[10]}')
        for n, l in posts.items():
            bal[n] += sum(x[3] for x in l); count += len(l); hist[n] = (hist.get(n, []) + [(mmtt, a, v, x) for _, v, a, x in sorted(l)])[-MAX[art[n]]:]; last[n] = day
        for n in [n for n in marked if bal[n] == 0]: marked.discard(n); hist.pop(n, None); del bal[n]
        assert sum(bal.values()) == int(e[15].replace('.', '').replace(',', '')), (day, sum(bal.values()), e[15])
for n, x in closing.items():
    if n in bal:
        bal[n] += x
        if x and hist.get(n): hist[n] = (hist[n] + [(mmtt, 21, 0, x)])[-MAX[art[n]]:]; last[n] = day
for kind, f in (('P', 'priv'), ('B', 'ges')): rows = [n for n in sorted(bal) if art[n] == kind and hist.get(n)]; (out / f).write_bytes(b''.join(record(n, last[n], bal[n], hist[n], kind) for n in rows)); print(f, len(rows), 'accounts')
print(count, 'movements in the month')
