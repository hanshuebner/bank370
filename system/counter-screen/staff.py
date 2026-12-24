#!/usr/bin/env python3
"""Imitated staff at the terminals of the branches and the head office (wish of the director, 1 June 1977): they sign on, look up accounts and movements, and sign off. They post nothing.
staff.py run      work until told to stop; started by `bankctl places`
staff.py home     everybody signs off; they come back after `bankctl places`, or by themselves after 20 minutes
staff.py leave X  terminal X is wanted by a real person; the page asks for it (port 3279, this computer only)
staff.py who      what they are doing
Their numbers begin with 8 (8001 to 8044), so that Internal Audit can tell them from people. They work only from Monday to Friday in opening hours, and while OS/360 is up only the head office, at normal clock and with the counters open (1 September 1977); while the clock runs through the days of a month they stay (STAFF=stay, a day takes four seconds): they must not slow anything down."""
import datetime as dt, json, os, random, secrets, socket, sys, threading, time
from pathlib import Path
SYS = Path(__file__).resolve().parents[1]; ROOT = SYS.parent; WORK = SYS / 'work'; sys.path[:0] = [str(ROOT / 'tools'), str(SYS / 'kasse')]
PORT, CODES, NOW = 3279, WORK / 'staff-codes', WORK / 'staff.json'
GROUP = {'VORST1': 'V', 'RECHN1': 'R', 'RECHN2': 'R', 'SPAR1': 'O', 'ZAHL1': 'O', 'ZAHL2': 'O', 'KREDIT1': 'D', 'KREDIT2': 'D', 'KREDIT3': 'D', 'AUSL1': 'A', 'AUSL2': 'A', 'REV1': 'I'}      # the secretary's and the personnel department's terminals stay free: no function for them
PACE = float(os.environ.get('PACE', 1))      # less than 1: faster, for tests
MONTH = 25000      # inquiries in one month at most: a CMS file, and so the record of the inquiries, ends at 65,535 lines
counter = lambda n: len(n) == 4 and n[2] == 'K'      # E1K2: a branch, not SEKR1
def roster():
    """Terminal -> number, group, secret number. The list with the secret numbers is not in git."""
    from configparser import ConfigParser
    c = ConfigParser(inline_comment_prefixes=(';',)); c.optionxform = str; c.read(SYS / 'config/machine.conf')
    old = dict(l.split() for l in CODES.read_text().splitlines()) if CODES.exists() else {}; out = {}
    for i, n in enumerate(sorted(n for n, v in c['terminals'].items() if 'Counter' in v or 'Head office' in v)):
        no = f'{8001 + i}'; old.setdefault(no, f'{secrets.randbelow(900000) + 100000}')
        if counter(n) or n in GROUP: out[n] = no, GROUP.get(n, 'K'), old[no]
    text = ''.join(f'{k} {v}\n' for k, v in sorted(old.items()))
    if not CODES.exists() or CODES.read_text() != text:
        with open(os.open(CODES, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as g: g.write(text)
    return out
def ask(text, seconds=40):
    try:
        with socket.create_connection(('127.0.0.1', PORT), 2) as s: s.settimeout(seconds); s.sendall(text.encode()); return s.recv(65536).decode()
    except OSError: return ''
class Office:
    def __init__(s):
        import runpy
        s.bank = runpy.run_path(str(SYS / 'bankctl'), run_name='bankctl'); s.port = int(s.bank['config']()[0]['terminal_port'])
        s.lock = threading.Lock(); s.books(); s.calm = False; s.fast = False; s.guest = False; s.open = {}; s.away = {}; s.quiet = 0; s.count = 0; s.wrong = 0; s.month = ''; s.times = []
        if NOW.exists():
            try: o = json.loads(NOW.read_text()); s.month, s.count = o['month'], o['count']
            except (ValueError, KeyError): pass
    def books(s):
        """The accounts to ask for and their balances at the last month's end; again after every month-end (on 1 July 1977 they still had May's)."""
        import importlib, books as b; b = importlib.reload(b); s.of = [p for p in b.months() if Path(p).stem < f"{s.bank['machine_now']():%Y-%m}"][-1]      # what month-end.sh loaded; the books may be a month ahead
        acc, gone, bal = b.accounts(), b.closed(), {x['account']: int(x['closing_pf']) for x in b.read(s.of)}; r = random.Random(1)
        rows = [(x['new_number'], acc[x['account']]) for x in b.read(b.BANK / 'new-numbers.csv') if x['account'] in bal and x['account'] not in gone]
        kind = {c: v['kind'] for c, v in b.customers().items()}
        s.private = r.sample([n for n, a in rows if kind[a['customer']] != 'F' and a['product'] in ('GP', 'SP')], 3000); s.business = r.sample([n for n, a in rows if kind[a['customer']] == 'F' and a['product'] == 'GB'], 1000)
        want = set(s.private + s.business); s.saldo = {x['new_number']: bal[x['account']] for x in b.read(b.BANK / 'new-numbers.csv') if x['new_number'] in want}
    def works(s, name=''):
        """May somebody sit here now? The branches close from 12:30 to 14:00."""
        if time.time() < s.quiet or not s.calm or s.guest and (counter(name) or name == 'KREDIT1'): return False      # KREDIT1 signs the blocks at OS/360
        if s.fast: return s.count < MONTH and time.time() >= s.away.get(name, 0)      # a day takes four seconds: nobody goes home in between
        now = s.bank['machine_now'](); h = now.hour + now.minute / 60; m = f'{now:%Y-%m}'
        if m != s.month: s.month, s.count = m, 0
        if s.count >= MONTH or now.weekday() > 4 or time.time() < s.away.get(name, 0): return False
        return (8.25 <= h < 12.5 or 14 <= h < 16) if counter(name) else 7.75 <= h < 16.5
    def watch(s):
        """Machine on, OS/360 down? And does the clock run fast?"""
        while True:
            try: v = json.loads(s.bank['CLOCK'].read_text())['speed']; s.fast = v > 1; s.guest = s.bank['run']('tmux', 'has-session', '-t', '=mvs').returncode == 0; s.calm = s.bank['alive']() and (not s.guest or v == 1 and s.bank['counters_open']())
            except (OSError, ValueError, KeyError): s.calm = False
            time.sleep(2)
    def note(s): NOW.write_text(json.dumps(dict(month=s.month, count=s.count, wrong=s.wrong, open=sorted(s.open), pid=os.getpid(), at=time.time(), answer=round(sorted(s.times[-200:])[len(s.times[-200:]) // 2], 2) if s.times else None)))
    def seat(s, name, no, group, code):
        """One terminal, for ever: free, or somebody there."""
        from load import Terminal, AID; AID.update(pf12=0x7C, pf8=0xF8); r = random.Random(no)
        time.sleep(r.uniform(0, 40) * PACE)
        while True:
            if not s.works(name): time.sleep(3); continue
            t = None
            try:
                with s.lock: t = Terminal(name, s.port); t.slow = not s.fast
                s.open[name] = t; s.note(); s.shift(t, name, no, group, code, r)
            except (OSError, AssertionError, ValueError) as e:
                if s.fast: s.away[name] = time.time() + 2      # signed off by the fast clock: once more
                else: s.away[name] = time.time() + 60; self_said(name, e)
            finally:
                s.open.pop(name, None); s.note()
                if t:
                    try: t.sock.close()
                    except OSError: pass
            time.sleep(r.uniform(5, 90) / (10 if s.fast else 1) if s.works(name) else 3)
    def shift(s, t, name, no, group, code, r):
        def until(word, k=None, seconds=25):
            """Press a key and read until the word is on the screen."""
            began = time.monotonic()
            if k: t.press(k)
            while word not in t.text():
                left = began + seconds - time.monotonic()
                if left <= 0: raise ValueError(f'waited for {word}')
                t.wait(min(left, 3))
            return time.monotonic() - began
        def field(value, width):
            a = sorted(a for a in t.attr if not t.attr[a] & 0x20)
            for x, v, w in zip(a, value, width):
                for i, c in enumerate(f'{v:{w}}'): t.buf[x + 1 + i] = c.encode('cp037')[0]
                t.attr[x] |= 1; t.cur = x + 1 + len(v)
        def rest(a, b):
            end = time.time() + r.uniform(a, b) * PACE / (10 if s.fast else 1)
            while time.time() < end and s.works(name): time.sleep(.5)
            return s.works(name)
        until('JEDE AUSKUNFT WIRD NOTIERT'); 
        if not rest(1, 15): return
        field((no, code), (4, 6)); t.press('enter'); end = time.time() + 25
        while 'NOTIERT' in t.text() and time.time() < end: t.wait(3)
        if 'FUNKTION WAEHLEN' not in t.text() and 'KONTONUMMER EINGEBEN' not in t.text(): raise ValueError('not signed on')
        single = 'KONTOAUSKUNFT' in t.text() and 'BITTE FUNKTION' not in t.text(); now = None
        try:
            for _ in range(r.randint(8, 40)):
                f = 2 if single or r.random() < {'K': .15, 'V': .5, 'R': .3, 'O': .2, 'D': .5, 'I': .3}.get(group, 1) else 1
                if f != now and not single:
                    if now: until('BITTE FUNKTION', 'pf3')
                    field((str(f),), (2,)); until('KONTOAUSKUNFT GESCH' if f == 2 else 'KONTOAUSKUNFT PRIV', 'enter')
                now = f; n = r.choice(s.business if f == 2 else s.private); field((n,), (8,)); s.times.append(s.inquire(t, n))
                with s.lock: s.count += 1
                if 'PF8 =' in t.text() and r.random() < .3:
                    t.press('pf8'); t.wait(10)
                    if 'UMSAETZE ' + n in t.text(): rest(3, 20); until('KONTOAUSKUNFT', 'pf3')
                s.note()
                if not rest(25, 150): break
        finally:
            t.press('pf12'); t.wait(1 if s.fast else 4)
    def inquire(s, t, n):
        b = time.monotonic(); t.press('enter')
        while time.monotonic() < b + 25:
            if t.wait(5):
                x = t.text()
                if s.fast and 'EINGABE = ANMELDEN' in x: raise TimeoutError('signed off')      # who does nothing for some minutes is signed off; in the fast days they are over in no time
                v = s.saldo[n]; right = f'{abs(v) // 100:,}'.replace(',', '.') + f',{abs(v) % 100:02d}' + ('-' if v < 0 else '')      # the balance in the books
                if right not in x.replace(' ', ' ').split(): s.wrong += 1; self_said('wrong answer for', n, x[1700:1900].strip())
                return time.monotonic() - b
        raise ValueError('no answer')
    def home(s, minutes=20):
        s.quiet = time.time() + 60 * minutes; end = time.time() + 30
        while s.open and time.time() < end: time.sleep(.2)
        return f'{len(s.open)} still there'
    def serve(s):
        with socket.create_server(('127.0.0.1', PORT), reuse_port=False) as d:
            while True:
                c, _ = d.accept()
                with c:
                    try:
                        c.settimeout(3); w = c.recv(100).decode().split()
                        if w[:1] == ['home']: a = s.home()
                        elif w[:1] == ['come']: s.books(); s.quiet = 0; a = 'good morning'
                        elif w[:1] == ['leave'] and len(w) == 2:
                            s.away[w[1]] = time.time() + 600; end = time.time() + 8
                            while w[1] in s.open and time.time() < end: time.sleep(.1)
                            a = 'busy' if w[1] in s.open else 'free'
                        else: a = json.dumps(dict(open=sorted(s.open), count=s.count, wrong=s.wrong, seconds=s.times[-200:]))
                        c.sendall(a.encode())
                    except OSError: pass
def self_said(*a): print(f'{dt.datetime.now():%m-%d %H:%M:%S}', *a, file=sys.stderr, flush=True)
def run():
    o = Office(); o.note(); people = roster(); only = os.environ.get('SEATS', '').split()
    for name, (no, group, code) in people.items():
        if not only or name in only: threading.Thread(target=o.seat, args=(name, no, group, code), daemon=True).start()
    threading.Thread(target=o.watch, daemon=True).start(); o.serve()
if __name__ == '__main__':
    w = sys.argv[1:] or ['who']; run() if w == ['run'] else print(ask(' '.join(w)) or 'nobody is working')
