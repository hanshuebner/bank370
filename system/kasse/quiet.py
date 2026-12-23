#!/usr/bin/env python3
"""quiet.py DIR N: a terminal goes off while nothing is under way and somebody switches it on again. Whatever key comes first, also with an account number typed on the empty screen, the program must ask for a new sign-on."""
import sys, threading, time
from pathlib import Path
from load import AID, CODE, EOR, IAC, NAME, Terminal, signon
rows = (Path(sys.argv[1]) / 'konten').read_text().splitlines(); N = int(sys.argv[2]); bad, done, lock = [], [], threading.Lock()
CASES = [(form, key, typed) for form in ('counter', 'account', 'blocks') for key in ('clear', 'enter', 'pf3', 'pf4', 'pf5', 'pf6', 'pf9') for typed in (False, True) if not (typed and key == 'clear')]
def blank(t, key, typed):
    """What a 3277 without fields sends: key, cursor, then all that was typed, without field addresses."""
    if key == 'clear': t.press(key); return
    n = len(typed); t.queue.clear(); t.sock.sendall(bytes((AID[key], CODE[n >> 6], CODE[n & 63])) + typed.encode('cp037') + bytes((IAC, EOR)))
def one(i):
    t = Terminal(NAME(i)); end = time.monotonic() + 40
    while 'EBERSBRUECKER' not in t.line(1) and time.monotonic() < end: t.wait(2) or t.key('clear', 3)
    for form, key, typed in CASES[i - 1::N]:
        ok = signon(t, f'{9000 + i}'); no = rows[1000 * i][:8]
        if form == 'account': t.fill(5, no, 8); t.key('enter'); ok = ok and 'SALDO' in t.line(14)
        if form == 'blocks': t.key('pf9')
        t.sock.close(); time.sleep(1.5)
        t = Terminal(NAME(i)); t.wait(1); empty = 'EBERSBRUECKER' not in t.line(1)      # only the emulator's greeting
        blank(t, key, no if typed else ''); t.wait(5); asked = 'ANMELDUNG' in t.line(1)
        with lock:
            done.append(empty)
            if not (ok and empty and asked): bad.append((i, form, key, typed, f'signed on {ok}, screen empty {empty}, asked {asked}', t.line(1), t.line(22)))
        if not asked: return
    t.sock.close()
th = [threading.Thread(target=one, args=(i,)) for i in range(1, N + 1)]; [x.start() for x in th]; [x.join() for x in th]
print(len(done), 'of', len(CASES), 'cases tried,', len(bad), 'wrong'); [print(*b) for b in bad]; sys.exit(bool(bad) or len(done) != len(CASES))
