"""Let somebody look over the shoulder of the imitated staff (wish of the director, 1 September 1977).
Every program that sits at terminals (load.Terminal) answers at a socket of its own, system/work/watch/PID.sock: `names` or the names of terminals; the answer is JSON. The page
(`bankctl web`, /watch) asks there. Nothing is sent to the bank's machine for it and nothing is written down. What a 3277 would not show (secret numbers) is blanked here, before it leaves the program."""
import json, os, socket, threading, time, weakref
from pathlib import Path
DIR = Path(__file__).resolve().parents[1] / 'work/watch'
seats, asked, guard = weakref.WeakValueDictionary(), {}, threading.Lock()
def picture(t):
    """The screen as a person sees it: 1,920 characters, the bright stretches, the cursor."""
    buf, attr = list(t.buf), sorted(dict(t.attr).items()); text = list(bytes(b if b > 0x3F else 0x40 for b in buf).decode('cp037')); bright = []
    for i, (p, a) in enumerate(attr):
        text[p] = ' '; end = attr[i + 1][0] if i + 1 < len(attr) else 1920 + attr[0][0]      # the last field goes on at the top
        for q in range(p + 1, end):
            if a & 0x0C == 0x0C: text[q % 1920] = ' '
        if a & 0x0C == 8: bright += [[p + 1, min(end, 1920)]] + ([[0, end - 1920]] if end > 1920 else [])
    return dict(text=''.join(text), bright=bright, cur=t.cur)
def answer(words):
    here = {n: t for n, t in list(seats.items()) if t.sock.fileno() >= 0}
    if words == ['names']: return sorted(here)
    for n in words: asked[n] = time.monotonic()
    return {n: picture(here[n]) for n in words if n in here}
def serve():
    DIR.mkdir(mode=0o700, exist_ok=True)
    for f in DIR.glob('*.sock'):
        if not Path(f'/proc/{f.stem}').exists(): f.unlink(missing_ok=True)
    f = DIR / f'{os.getpid()}.sock'; f.unlink(missing_ok=True); s = socket.socket(socket.AF_UNIX); s.bind(str(f)); f.chmod(0o600); s.listen(8)
    while True:
        c, _ = s.accept()
        with c:
            try: c.settimeout(1); c.sendall(json.dumps(answer(c.recv(2000).decode().split())).encode())
            except (OSError, ValueError): pass
def add(t):
    """A terminal is switched on. Watching must never keep anybody from working."""
    with guard:
        first = not seats and not any(x.name == 'watch' for x in threading.enumerate()); seats[t.name] = t
        if first: threading.Thread(target=lambda: quiet(serve), name='watch', daemon=True).start()
def quiet(f):
    try: f()
    except OSError as e: print('nobody can watch:', e, flush=True)
def look(t, seconds=1.5):
    """Before a key: if somebody is watching, leave them time to read what was typed. Only where the program has set t.slow."""
    if getattr(t, 'slow', False) and time.monotonic() - asked.get(t.name, -99) < 4: time.sleep(seconds)
def collect(words):
    """For the page: the answers of all programs together."""
    out = {}
    for f in DIR.glob('*.sock'):
        try:
            with socket.socket(socket.AF_UNIX) as s:
                s.settimeout(1); s.connect(str(f)); s.sendall(' '.join(words).encode()); s.shutdown(socket.SHUT_WR); b = b''
                while d := s.recv(65536): b += d
            a = json.loads(b); out |= dict.fromkeys(a) if isinstance(a, list) else a
        except (OSError, ValueError): pass
    return out
