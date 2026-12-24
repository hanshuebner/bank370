#!/usr/bin/env python3
"""The load program of decision 61: imitated terminals at the counters' program KASSE under OS/360, on a copy of the accounts.
load.py accounts DIR            accounts of the last month-end (DIR/konten), staff and stopped checks (DIR/karten). The staff numbers 9001 to 9050 are invented.
load.py run DIR N SECONDS [PACE] [SEED] [FROM]   N terminals LAST01.. at work; PACE seconds between two transactions of one terminal (0 = as fast as it goes)
load.py places DIR N            the first N places: real address, address in the guest, name
load.py stop DIR N              sign off and close the program
load.py check DIR LISTING       the second calculation: start plus all postings, compared with the job klist
What the terminals were told goes to DIR/told.jsonl, one line for each answer."""
import json, os, random, socket, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import watch
ROOT = Path(__file__).resolve().parent.parent.parent
IAC, DONT, DO, WONT, WILL, SB, SE, EOR = 255, 254, 253, 252, 251, 250, 240, 239
CODE = [0x40] + list(range(0xC1, 0xCA)) + list(range(0x4A, 0x50)) + [0x50] + list(range(0xD1, 0xDA)) + list(range(0x5A, 0x60)) + [0x60, 0x61] + list(range(0xE2, 0xEA)) + list(range(0x6A, 0x70)) + list(range(0xF0, 0xFA)) + list(range(0x7A, 0x80))
AID = {'enter': 0x7D, 'pf3': 0xF3, 'pf4': 0xF4, 'pf5': 0xF5, 'pf6': 0xF6, 'pf9': 0xF9, 'clear': 0x6D}
def places():
    """Real address, address in the guest, name at the emulator of the 47 places of the trial: 31 free lines of VM, in the evening also the 14 terminals of the head office and two of the programmers."""
    real = [f'{0xC0 + i:03X}' for i in range(16)] + ['1CE'] + [f'{0x2C8 + i:03X}' for i in range(7)] + [f'{0x3C8 + i:03X}' for i in range(7)] + ['010', '011', '012', '013', '014', '015', '016'] + [f'{0x1C0 + i:03X}' for i in range(7)] + ['1CC', '1CA']
    if os.environ.get('PLACES'):      # real terminals by name, in this order
        from configparser import ConfigParser
        c = ConfigParser(inline_comment_prefixes=(';',)); c.optionxform = str; c.read(ROOT / 'system/config/machine.conf')
        return [(c['terminals'][n].split()[0], f'{0xC0 + i:03X}', n) for i, n in enumerate(os.environ['PLACES'].split(','))]
    own = dict(zip(real[31:], 'VORST1 RECHN1 RECHN2 SPAR1 REV1 SEKR1 ZAHL1 ZAHL2 KREDIT1 KREDIT2 KREDIT3 AUSL1 AUSL2 PERS1 PROG3 PROG1'.split()))
    return [(r, f'{(0xC0 if i < 32 else 0x3C0 - 32) + i:03X}', own.get(r, f'LAST{i + 1:02d}')) for i, r in enumerate(real)]
NAME = lambda i: places()[int(i) - 1][2]
TEST = {f'{9000 + i}': f'{(7919 * i) % 900000 + 100000:06d}' for i in range(1, 51)}
BLOCKS = float(os.environ.get('BLOCKS', 0))      # share of the transactions at every fourth terminal that enter a stop, a block or a release
class Terminal:
    """A 3277: 1,920 places, fields, modified fields."""
    def __init__(s, name, port=3270):
        s.name, s.buf, s.attr, s.cur, s.rec, s.n = name, [0x40] * 1920, {}, 0, bytearray(), 0
        s.sock = socket.create_connection(('127.0.0.1', port), 10); s.state, s.cmd, s.sub, s.done = 'data', 0, bytearray(), set(); s.queue = []; watch.add(s)
    def feed(s, timeout):
        s.sock.settimeout(timeout); data = s.sock.recv(65536)
        if not data: raise OSError('closed')
        for b in data:
            if s.state == 'data':
                if b == IAC: s.state = 'iac'
                else: s.rec.append(b)
            elif s.state == 'iac':
                s.state = 'data'
                if b == IAC: s.rec.append(b)
                elif b == EOR: s.queue.append(bytes(s.rec)); s.rec.clear()
                elif b in (DO, DONT, WILL, WONT): s.cmd, s.state = b, 'opt'
                elif b == SB: s.sub.clear(); s.state = 'sub'
            elif s.state == 'opt':
                s.state = 'data'
                if (s.cmd, b) not in s.done:
                    s.done.add((s.cmd, b)); ok = b in (0, 24, 25)
                    if s.cmd == DO: s.sock.sendall(bytes((IAC, WILL if ok else WONT, b)))
                    if s.cmd == WILL: s.sock.sendall(bytes((IAC, DO if ok else DONT, b)))
            elif s.state == 'sub':
                if b == IAC: s.state = 'subiac'
                else: s.sub.append(b)
            else:
                s.state = 'data'
                if b == SE and s.sub[:2] == bytes((24, 1)): s.sock.sendall(bytes((IAC, SB, 24, 0)) + f'IBM-3278-2@{s.name}'.encode() + bytes((IAC, SE)))
    def show(s, r):
        """Write one record into the screen; True when the keyboard is free again."""
        if not r: return False
        s.n += len(r); i, free = 0, False
        if r[0] in (0xF5, 0x05, 0x7E, 0x0D): s.buf = [0x40] * 1920; s.attr = {}; p = 0
        elif r[0] in (0xF1, 0x01): p = s.cur
        elif r[0] in (0x6F, 0x0F): s.clear(); return True
        else: return False
        if len(r) > 1: free = bool(r[1] & 2); i = 2
        if len(r) > 1 and r[1] & 1: s.attr = {k: v & ~1 for k, v in s.attr.items()}
        ad = lambda j: CODE.index(r[j]) * 64 + CODE.index(r[j + 1]) if r[j] in CODE else ((r[j] & 63) << 8) + r[j + 1]
        while i < len(r):
            b = r[i]
            if b == 0x11: p = ad(i + 1) % 1920; i += 3
            elif b == 0x1D: s.attr[p] = r[i + 1]; s.buf[p] = 0x40; p = (p + 1) % 1920; i += 2
            elif b == 0x3C:
                to = ad(i + 1) % 1920; q = p
                while True:
                    s.buf[q] = r[i + 3]; s.attr.pop(q, None); q = (q + 1) % 1920
                    if q == to: break
                p = to; i += 4
            elif b == 0x13: s.cur = p; i += 1
            else: s.buf[p] = b; s.attr.pop(p, None); p = (p + 1) % 1920; i += 1
        return free
    def clear(s):
        for a in s.attr:
            if not s.attr[a] & 0x20:
                p = a + 1
                while p < 1920 and p not in s.attr: s.buf[p] = 0; p += 1
    def text(s): return bytes(b if b > 0x3F else 0x40 for b in s.buf).decode('cp037')
    def line(s, n): return s.text()[(n - 1) * 80:n * 80].rstrip()
    def wait(s, seconds=30):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            while s.queue:
                if s.show(s.queue.pop(0)): return True
            try: s.feed(max(.05, end - time.monotonic()))
            except TimeoutError: pass
        return False
    def fill(s, line, value, width):
        a = (line - 1) * 80 + 19; assert a in s.attr and not s.attr[a] & 0x20, (s.name, line, s.text())
        for i, c in enumerate(f'{value:{width}}'): s.buf[a + 1 + i] = c.encode('cp037')[0]
        s.attr[a] |= 1; s.cur = a + 1 + len(value.rstrip())
    def key(s, k, seconds=30):
        """Press a key; returns the seconds until the keyboard is free again, None if no answer came."""
        t = s.press(k); return time.monotonic() - t if s.wait(seconds) else None
    def press(s, k):
        watch.look(s)
        ad = lambda p: bytes((CODE[p >> 6], CODE[p & 63])); out = bytearray((AID[k],))
        if k != 'clear':
            out += ad(s.cur)
            for a in sorted(s.attr):
                if s.attr[a] & 1 and not s.attr[a] & 0x20:
                    e = a + 1
                    while e < 1920 and e not in s.attr: e += 1
                    out += b'\x11' + ad(a + 1) + bytes(b for b in s.buf[a + 1:e] if b)
        s.queue.clear(); t = time.monotonic(); s.n = 0; s.sock.sendall(bytes(out).replace(b'\xff', b'\xff\xff') + bytes((IAC, EOR))); return t
BREAK = float(os.environ.get('BREAK', 0))        # share of the postings at every third terminal in which the line breaks
def signed(v, n):
    t = f'{abs(v):0{n}d}'; return t if v >= 0 else t[:-1] + '}JKLMNOPQR'[int(t[-1])]
def unsigned(t):
    c = t[-1]; k = '}JKLMNOPQR'.find(c)
    if k >= 0: return -int(t[:-1] + str(k))
    k = '{ABCDEFGHI'.find(c); return int(t[:-1] + (str(k) if k >= 0 else c))
def accounts(d):
    sys.path.insert(0, str(ROOT / 'tools')); import books as b
    acc, gone, num, cust = b.accounts(), b.closed(), {x['account']: x['new_number'] for x in b.read(b.BANK / 'new-numbers.csv')}, b.customers()
    bal = {x['account']: int(x['closing_pf']) for x in b.read(b.months()[-1])}; blocked, stops = {}, []; off = [o['office'] for o in b.read(b.BANK / 'offices.csv')]
    for x in b.read(b.BANK / 'blocks.csv'):
        if x['kind'] == 'S': stops.append(f"S{num[x['account']]}{x['from_no']:>8}{x['to_no']:>8}")
        elif x['until'] > b.clock()['date']: blocked[x['account']] = 'K' if 'K' in (x['kind'], blocked.get(x['account'])) else 'V'      # attachment (D) or bankruptcy (K)
    rows = []
    for k, v in bal.items():
        if k not in num or k in gone: continue
        a = acc[k]; p = a['product']
        if p[:2] not in ('GP', 'GB', 'SP') and not p.startswith('S'): continue
        c = cust[a['customer']]; name = (c.get('name') or '').upper()
        for x, y in (('Ä', 'AE'), ('Ö', 'OE'), ('Ü', 'UE'), ('ß', 'SS'), ('É', 'E')): name = name.replace(x, y)
        name = ''.join(ch if ch.isalnum() and ch.isascii() or ch in ' .,&-/' else ' ' for ch in name)
        rows.append(f"{num[k]}{'S' if p[0] == 'S' else 'G'} {blocked.get(k, ' ')}{off.index(a['office']) + 1:02d}{signed(v, 13)}{int(a['limit_pf'] or 0):011d}{0:011d}{name[:30]:30}  ")
    rows.sort(); (d / 'konten').write_text('\n'.join(rows) + '\n')
    (d / 'karten').write_text(''.join(f"P{n}{c}{'E' if n == '9050' else 'D' if n >= '9040' else 'K'}\n" for n, c in TEST.items()) + '\n'.join(sorted(set(stops))) + '\n')
    print(len(rows), 'accounts', sum(r[8] == 'S' for r in rows), 'savings', len(set(stops)), 'stopped checks', len(blocked), 'blocked', 'total', sum(unsigned(r[13:26]) for r in rows))
def money(t): t = t.strip().replace('.', '').replace(',', ''); return -int(t[:-1]) if t.endswith('-') else int(t or 0)
def german(v): return f'{v // 100},{v % 100:02d}'
def signon(t, person):
    if 'ANMELDUNG' not in t.line(1): t.key('pf3')
    t.fill(5, person, 4); t.fill(7, TEST[person], 6); t.key('enter'); return 'KASSE' in t.line(1)
def work(d, i, seconds, pace, seed, rows, stops, tell, first):
    r = random.Random(f'{seed}-{i}'); t = Terminal(NAME(i)); me = f'{9000 + i}'
    end = time.monotonic() + 90
    while 'EBERSBRUECKER' not in t.line(1):          # first the emulator's own greeting
        if time.monotonic() > end: tell(i, what='no form'); return
        t.wait(5) or t.key('clear', 5)          # who comes later presses a key
    before = t.line(19)
    if not signon(t, me): tell(i, what='no sign-on', screen=t.text()); return
    tell(i, what='on', last=t.line(19)); hot = random.Random(seed).sample(rows, 12); end = time.monotonic() + seconds
    while time.monotonic() < end:
        if pace: time.sleep(r.expovariate(1 / pace))
        k = r.random(); row = r.choice(hot if k < .35 else rows); check = ''
        if k > .985 and stops: s = r.choice(stops); row = [x for x in rows if x[:8] == s[1:9]]; row = row[0] if row else r.choice(rows); check = s[9:17]
        if BLOCKS and i % 4 == 0 and r.random() < BLOCKS:          # a block, with the second signature, on one of the busy accounts
            t.key('pf9'); art, no = r.choice('CCCGVVKFF'), r.choice(hot)[:8]; ck = f'{r.randrange(10 ** 8 - 100):08d}'; many = r.choice((1, 1, 5, 10)) if art == 'C' else 1; t.fill(5, no, 8); t.fill(7, art + (f'{many}' if many > 1 else ''), 3);
            if art == 'G' and stops: s = r.choice(stops); no, ck = s[1:9], s[9:17]; t.fill(5, no, 8)
            t.fill(9, ck, 8); t.fill(11, '9041', 4); t.fill(13, TEST['9041'], 6); s = t.key('enter')
            if s is None: tell(i, what='silence', account=no, block=art); return
            tell(i, what='block', s=round(s, 3), n=t.n, account=no, art=art, check=ck, message=t.line(22).strip())
            if 'EINGETRAGEN,' not in t.line(22): tell(i, what='WRONG', screen=t.text()); return
            art == 'C' and stops.append(f'S{no}{ck}{int(ck) + many - 1:08d}'); continue
        no = row[:8]; t.fill(5, no, 8); t.fill(7, '', 11); t.fill(9, '', 8); s = t.key('enter')
        if s is None: tell(i, what='silence', account=no); return
        tell(i, what='inquiry', s=round(s, 3), n=t.n, account=no, name=t.line(11)[20:].strip(), balance=money(t.line(14)[20:40]) if 'SALDO' in t.line(14) else None)
        if 'JOURNAL VOLL' in t.line(22): tell(i, what='journal full'); break
        if 'SALDO' not in t.line(14): tell(i, what='WRONG', screen=t.text()); return
        if r.random() < .35 and not check: continue
        if BREAK and i % 3 == 0 and r.random() < BREAK:          # the line breaks at the moment of the posting; after a new sign-on the screen shows the last posting of this place
            n = r.randrange(1000, 60000); t.fill(7, german(n), 11); t.fill(9, '', 8); sent = time.time(); t.press('pf5'); t.sock.close(); tell(i, what='cut', account=no, amount=n, sent=sent); time.sleep(r.choice((.1, 1, 4)))
            t = Terminal(NAME(i)); t.wait(2); end2 = time.monotonic() + 40
            while 'EBERSBRUECKER' not in t.line(1) and time.monotonic() < end2: t.key(r.choice(('clear', 'enter', 'pf5', 'pf6', 'pf9')), 3)          # whatever key comes first on the empty screen
            'ANMELDUNG' in t.line(1) or tell(i, what='WRONG', screen='STILL SIGNED ON'.ljust(1920))          # nobody may go on under the sign-on of the one before
            if 'EBERSBRUECKER' not in t.line(1): tell(i, what='no form'); return
            if not signon(t, me): tell(i, what='no sign-on', screen=t.text()); return
            tell(i, what='on again', last=t.line(19), account=no, amount=n); continue
        v = r.randrange(1000, 60000); v = v if r.random() < .5 else v // 100 * 100; key = 'pf6' if check or r.random() < .5 else 'pf5'
        t.fill(7, german(v), 11); check and t.fill(9, check, 8); sent = time.time(); s = t.key(key)
        if s is None: tell(i, what='silence', account=no, amount=v, key=key, sent=sent); return
        m = t.line(22).strip(); ok = m == 'GEBUCHT'; tell(i, what='posting' if ok else 'refused', s=round(s, 3), n=t.n, account=no, amount=v, key=key, message=m, check=check, number=int(t.line(19)[20:27]) if ok else None, balance=money(t.line(14)[20:40]))
        if not ok and not m.startswith('NICHT GEBUCHT'): tell(i, what='WRONG', screen=t.text()); return
    t.key('pf3'); tell(i, what='off')
def run(d, n, seconds, pace=0, seed='1', first=1):
    rows = (d / 'konten').read_text().splitlines(); stops = [x for x in (d / 'karten').read_text().splitlines() if x[0] == 'S']; lock = threading.Lock(); f = open(d / 'told.jsonl', 'a')
    def tell(i, **x):
        with lock: f.write(json.dumps({'place': i, 'at': round(time.time(), 3), **x}) + '\n'); f.flush()
    def one(i):
        try: work(d, i, seconds, pace, seed, rows, stops, tell, first)
        except OSError as e: tell(i, what='line gone', why=str(e))
    th = [threading.Thread(target=one, args=(i,)) for i in range(first, first + n)]; t0 = time.time(); [(x.start(), time.sleep(.15)) for x in th]; [x.join() for x in th]
    summary(d, t0)
def summary(d, since=0):
    x = [y for y in map(json.loads, open(d / 'told.jsonl')) if y['at'] >= since] or sys.exit('nothing told'); span = max(y['at'] for y in x) - min(y['at'] for y in x) or 1
    for w in ('inquiry', 'posting', 'refused'):
        s = sorted(y['s'] for y in x if y['what'] == w); c = [y['n'] for y in x if y['what'] == w]
        if s: print(f'{w:8} {len(s):6}  9 of 10 within {s[int(len(s) * .9)]:.2f} s, longest {s[-1]:.2f} s, characters {sum(c) / len(c):.0f}, at most {max(c)}')
    s = [y['s'] for y in x if y['what'] == 'block']; s and print(f'block    {len(s):6}  longest {max(s):.2f} s'); print('a second:', round(sum(y['what'] in ('inquiry', 'posting', 'refused') for y in x) / span, 1), {w: sum(y['what'] == w for y in x) for w in sorted({y['what'] for y in x})})
    for y in x:
        if y['what'] in ('WRONG', 'no sign-on'): print(y['place'], y['what'], '\n'.join(y['screen'][i:i + 80].rstrip() for i in range(0, 1920, 80) if y['screen'][i:i + 80].strip()))
def stop(d, n):
    t = Terminal(NAME(n)); t.wait(3); 'EBERSBRUECKER' in t.line(1) or t.key('clear', 5); signon(t, '9050'); t.fill(5, 'SCHLUSS', 8); print('closing' if t.key('pf3', 10) is not None else 'no answer')
def cut(stops, k, first, n, a=1):
    """n checks from first on are released, the rest of a stopped range stays; a: where the range stands in a row of stops."""
    lo, hi = int(first), int(first) + n - 1; out = []
    for s in stops:
        v, b = (int(s[a] or 0), int(s[a + 1] or 0)) if s[a].strip() else (1, 0)
        if s[0] != k or v > b or b < lo or v > hi: out.append(s); continue
        out += [(*s[:a], f'{x:08d}', f'{y:08d}', *s[a + 2:]) for x, y in ((v, lo - 1), (hi + 1, b)) if x <= y]
    return out
def check(d, listing):
    """Start plus journal, against the accounts on the disk and against what the tellers were told."""
    start = {r[:8]: r for r in (d / 'konten').read_text().splitlines()}; now = {k: unsigned(r[13:26]) for k, r in start.items()}; blocked = {k for k, r in start.items() if r[10] != ' '}; closed = {k for k, r in start.items() if r[10] == 'K'}
    stops = [(x[1:9], x[9:17], x[17:25]) for x in (d / 'karten').read_text().splitlines() if x[0] == 'S']; bad = []; journal, end, total = {}, {}, None; drawn = {k: int(r[37:48]) for k, r in start.items()}
    for l in open(listing, encoding='latin-1'):
        if 'JRN*' in l:
            j = l[l.index('JRN*') + 4:].rstrip('\n').ljust(100); nr = int(j[6:13]); journal[nr] = j
        elif 'KTO*' in l: q = l[l.index('KTO*') + 4:]; end[q[:8]] = (unsigned(q[9:22]), int(q[22:30]), q[8])
        elif l.lstrip().startswith('KONTEN ') and 'SUMME' in l: total = l.split()
    if sorted(journal) != list(range(1, len(journal) + 1)): bad.append('numbers of the journal are not complete')
    last, n = {}, 0
    for nr in sorted(journal):
        j = journal[nr]; art, k, bel = j[25], j[26:34], j[34:42]
        if art in 'VK': blocked.add(k); last[k] = nr
        if art == 'K': closed.add(k)
        if art == 'F': blocked.discard(k); closed.discard(k); last[k] = nr
        if art == 'C': stops.append((k, bel, f'{int(bel) + unsigned(j[42:53]) // 100 - 1:08d}'))
        if art == 'G': stops = cut(stops, k, bel, unsigned(j[42:53]) // 100)
        if art == '+' and k in closed: bad.append(f'{nr}: paid in on the closed account {k}')
        if art not in '+-': continue
        v, vor, nach = unsigned(j[42:53]), unsigned(j[53:66]), unsigned(j[66:79]); n += 1
        if vor != now[k]: bad.append(f'{nr}: {k} stood at {now[k]}, journal says {vor}')
        now[k] += v if art == '+' else -v; last[k] = nr
        if nach != now[k]: bad.append(f'{nr}: {k} should be {now[k]}, journal says {nach}')
        if art == '-':
            r = start[k]; drawn[k] = drawn.get(k, 0) + v
            if k in blocked: bad.append(f'{nr}: paid out from the blocked account {k}')
            if any(a == k and x <= bel <= y for a, x, y in stops): bad.append(f'{nr}: stopped check {bel} paid')
            if now[k] < -int(r[26:37]): bad.append(f'{nr}: {k} overdrawn')
            if r[8] == 'S' and drawn[k] > 200000: bad.append(f'{nr}: {k} more than 2,000 DM in the month')
    for k, nr in last.items():
        if end.get(k, (None, None))[:2] != (now[k], nr): bad.append(f'{k}: disk {end.get(k)}, calculated {now[k]}, last posting {nr}')
    for k in end:
        if k not in last: bad.append(f'{k}: changed without a posting')
    if not total or money(total[3].replace('.', '')) != sum(now.values()): bad.append(f'total {total}, calculated {sum(now.values())}')
    told = [json.loads(x) for x in open(d / 'told.jsonl')] if (d / 'told.jsonl').exists() else []; sure = [x for x in told if x['what'] == 'posting']; seen = set()
    for x in sure:
        j = journal.get(x['number'])
        if not j or j[26:34] != x['account'] or unsigned(j[42:53]) != x['amount'] or int(j[19:21]) != x['place'] or unsigned(j[66:79]) != x['balance']: bad.append(f'told but not so in the journal: {x}')
        if x['number'] in seen: bad.append(f"{x['number']} told twice")
        seen.add(x['number'])
    cuts = [x for x in told if x['what'] == 'cut']; back = [x for x in told if x['what'] == 'on again']; got = 0
    pairs = [(c, next((y for y in back if y['place'] == c['place'] and y['at'] > c['at']), None)) for c in cuts]
    for c, y in pairs:      # what the teller reads after a broken line must be true
        if not y: continue          # the machine stopped before the new sign-on
        shown = int(y['last'][20:28] or 0) if y['last'].strip() else 0; j = journal.get(shown); mine = bool(j) and shown not in seen
        there = [nr for nr, j in journal.items() if nr not in seen and j[25] in '+-' and int(j[19:21]) == c['place'] and j[26:34] == c['account'] and unsigned(j[42:53]) == c['amount']]
        if (shown in there) != bool(there): bad.append(f'after a broken line: shown {shown}, journal {there}, {c}')
        got += bool(there)
    cuts and print(len(cuts), 'times the line broke,', len(back), 'times signed on again,', got, 'of these postings are in the journal and were shown')
    open_ = [nr for nr in journal if journal[nr][25] in '+-' and nr not in seen]; print(f'{len(journal)} lines, {n} postings, {len(sure)} confirmed at the terminals, {len(open_)} in the journal without an answer to the teller {open_[:20]}, {sum(x["what"] == "silence" for x in told)} times silence')
    print('\n'.join(bad[:15]) if bad else 'everything right'); print(len(bad), 'differences'); sys.exit(bool(bad))
if __name__ == '__main__':
    a = sys.argv; d = Path(a[2]); d.mkdir(exist_ok=True)
    if a[1] == 'accounts': accounts(d)
    elif a[1] == 'run': run(d, int(a[3]), float(a[4]), float(a[5]) if len(a) > 5 else 0, a[6] if len(a) > 6 else '1', int(a[7]) if len(a) > 7 else 1)
    elif a[1] == 'places': [print(*x) for x in places()[:int(a[3])]]
    elif a[1] == 'stop': stop(d, a[3])
    elif a[1] == 'check': check(d, a[3])
