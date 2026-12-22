"""The line between a browser and one display terminal.

The browser draws the screen (terminal.js). This side speaks TN3270 with the machine and alone decides
which terminal it is, so that a browser cannot ask for another one.
"""
import secrets, socket, threading, time
IAC, DONT, DO, WONT, WILL, SB, SE, EOR = 255, 254, 253, 252, 251, 250, 240, 239
BINARY, TTYPE, OPT_EOR = 0, 24, 25
FORM = 'EBERSBRUECKER BANK AG'.encode('cp037')      # stands on every form of the counter; its PF12 signs off from anywhere
ASKS, LOGON, HIDDEN = 'PASSWORD'.encode('cp037'), 'LOGON CMSUSER', '@kennwort'.encode('cp037')      # the demonstration logs on without telling the browser the password
GONE, IDLE = 60, 30 * 60          # seconds without a browser, and without a key pressed

class Line:
    def __init__(self, port, name):
        self.name, self.sid = name, secrets.token_urlsafe(24)
        self.sock = socket.create_connection(('127.0.0.1', port), 5); self.sock.settimeout(5)
        self.records, self.first, self.open, self.why, self.form = [], 0, True, '', False; self.logon = self.asked = False
        self.news = threading.Condition(); self.seen = self.key = time.monotonic()
        threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        rec, cmd, opt, sub, state, answered = bytearray(), 0, 0, bytearray(), 'data', set()
        try:
            while self.open:
                now = time.monotonic()
                if now - self.seen > GONE: self.close('The browser went away.'); break
                if now - self.key > IDLE: self.close('Nobody typed for half an hour.'); break
                try: data = self.sock.recv(65536)
                except TimeoutError: continue
                if not data: break
                for b in data:
                    if state == 'data':
                        if b == IAC: state = 'iac'
                        else: rec.append(b)
                    elif state == 'iac':
                        state = 'data'
                        if b == IAC: rec.append(b)
                        elif b == EOR:
                            if rec[:1] and rec[0] in (0xF5, 0x05, 0x7E, 0x0D): self.form = FORM in rec
                            if ASKS in rec: self.asked = self.logon
                            with self.news: self.records.append(bytes(rec)); self.news.notify_all()
                            rec.clear()
                        elif b in (DO, DONT, WILL, WONT): cmd, state = b, 'option'
                        elif b == SB: sub.clear(); state = 'sub'
                    elif state == 'option':
                        state = 'data'
                        if (cmd, b) not in answered:
                            answered.add((cmd, b)); known = b in (BINARY, TTYPE, OPT_EOR)
                            if cmd == DO: self.sock.sendall(bytes((IAC, WILL if known else WONT, b)))
                            if cmd == WILL: self.sock.sendall(bytes((IAC, DO if known else DONT, b)))
                    elif state == 'sub':
                        if b == IAC: state = 'subiac'
                        else: sub.append(b)
                    elif state == 'subiac':
                        state = 'data'
                        if b == SE and sub[:2] == bytes((TTYPE, 1)):
                            self.sock.sendall(bytes((IAC, SB, TTYPE, 0)) + f'IBM-3278-2@{self.name}'.encode() + bytes((IAC, SE)))
        except OSError: pass
        self.close('The machine closed the line.')

    def close(self, why=''):
        with self.news:
            was, self.open = self.open, False
            if was: self.why = why
            self.news.notify_all()
        if was and self.form:         # nobody hung up: VM would keep the line to the counter program busy
            try: self.sock.sendall(bytes((0x7C, 0x40, 0x40, IAC, EOR))); time.sleep(0.5)
            except OSError: pass
        try: self.sock.shutdown(socket.SHUT_RDWR)
        except OSError: pass
        self.sock.close()

    def send(self, record, password=None):
        self.seen = self.key = time.monotonic(); typed = record.decode('cp037').upper()
        if password and self.asked and HIDDEN in record: record = record.replace(HIDDEN, password().encode('cp037'))
        self.asked = False; self.logon = typed.rstrip().endswith(LOGON)
        try: self.sock.sendall(record.replace(b'\xff', b'\xff\xff') + bytes((IAC, EOR)))
        except OSError: self.close('The machine closed the line.')

    def receive(self, n, wait=20):
        """Records from number n on; waits until there is one. The browser has all before n."""
        self.seen = time.monotonic()
        with self.news:
            drop = min(max(n - self.first, 0), len(self.records)); del self.records[:drop]; self.first += drop
            self.news.wait_for(lambda: self.records or not self.open, wait)
            self.seen = time.monotonic()
            return dict(records=[r.hex() for r in self.records], next=self.first + len(self.records), open=self.open, why=self.why)

lines, guard = {}, threading.Lock()
def sit_down(port, name, busy):
    """A new line to one terminal, or None when somebody sits there. busy() asks the machine."""
    with guard:
        for _ in range(12):       # after a page is loaded again, the old line needs a moment to end
            if not (name in lines and lines[name].open) and not busy(): break
            time.sleep(0.25)
        else: return None
        lines[name] = Line(port, name); return lines[name]
def find(name, sid):
    l = lines.get(name); return l if l and secrets.compare_digest(l.sid.encode(), sid.encode()) else None
