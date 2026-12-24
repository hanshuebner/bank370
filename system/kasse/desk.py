#!/usr/bin/env python3
"""The business of a real day at the counters (books: tools/movements.py, COUNTERS and LIVE), typed at the bank's own terminals.
desk.py cards DIR                  DIR/karten: staff numbers, secret numbers and groups of everybody who works here today (never in git)
desk.py opening DIR LISTING        the accounts as the counters got them (kkont) as DIR/konten, for the second calculation (load.py check)
desk.py play DIR DAY FILE...       places from PLACES: the counters first, the last one is Lending's. First the blocks that begin or end on DAY (blocks.csv), then every line of
                                   the FILEs (account, sign, pfennigs, check, J or why the books refuse it), each account always at the same counter. Any other answer than the books' is a fault
desk.py stop DIR                   the operator closes the program
desk.py blocks DIR DECK LISTING    the blocks after the evening against the books' deck (dates left aside: the screen knows no end)"""
import collections, datetime, json, os, random, re, sys, threading, time
from pathlib import Path
import load
from load import ROOT, NAME, Terminal, german, money, places, unsigned
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'system/counter-screen'), str(ROOT / 'system/demo')]
CODES = ROOT / 'system/work/counter-codes'; secret = lambda: {l[:4]: l[4:10] for l in CODES.read_text().splitlines()}
CHECKS, LEND, OPERATOR = ('0103', '0233'), ('0116', '0117'), '0264'      # who enters and who signs, as in blocks.csv
def tellers(office):
    import books; return [f"{int(x['no']):04d}" for x in books.read(ROOT / 'sim/people/staff.csv') if x['office'] == office and x['role'] == 'Teller']
def groups():
    """today_groups of the counter screen, without the rest of that program."""
    t = (ROOT / 'system/counter-screen/deck.py').read_text(); g = {}
    exec(f'from books import *\nfrom pathlib import Path\nROOT = Path({str(ROOT)!r})\n' + t[t.index('def today_groups'):t.index('\n# number, file')], g); return g['today_groups']()
def cards(d):
    g, c = groups(), secret(); rows = [f'P{n}{c[n]}{g[int(n)]}' for n in sorted(c) if int(n) in g]; f = d / 'karten'; f.touch(); f.chmod(0o600); f.write_text('\n'.join(rows) + '\n'); print(len(rows), 'staff numbers,', collections.Counter(r[-1] for r in rows))
def opening(d, listing):
    b = {}
    for l in open(listing, encoding='latin-1'):
        l = l.rstrip('\n').ljust(80)
        if re.match(r'\d{8}[SG] [ VK]\d\d\d{12}', l): b[l[:8]] = l[:13] + load.signed(unsigned(l[13:26]), 13) + f'{unsigned(l[26:37]):011d}{unsigned(l[37:48]):011d}' + l[48:80]
    (d / 'konten').write_text('\n'.join(b[k].rstrip() for k in sorted(b)) + '\n'); print(len(b), 'accounts', sum(unsigned(r[13:26]) for r in b.values()), 'giro', sum(unsigned(r[13:26]) for r in b.values() if r[8] == 'G'))
def on(t, who):
    end = time.monotonic() + 180
    while 'EBERSBRUECKER' not in t.line(1):
        assert time.monotonic() < end, t.text(); t.wait(3) or t.key('clear', 5)
    if 'ANMELDUNG' not in t.line(1): t.key('pf3')
    t.fill(5, who, 4); t.fill(7, secret()[who], 6); t.key('enter'); assert 'KASSE' in t.line(1), (t.name, who, t.line(22))
SAYS = {'J': 'GEBUCHT', 'D': 'NICHT GEBUCHT - BETRAG', 'S': 'NICHT GEBUCHT - KONTO', 'V': 'NICHT GEBUCHT - SCHECK'}
def bank_time():
    """What the bank's clock says (bankctl writes down every change of its speed)."""
    for _ in range(50):
        try: c = json.loads((ROOT / 'system/work/machine-clock.json').read_text()); break
        except (OSError, ValueError): time.sleep(.05)
    return datetime.datetime.fromisoformat(c['vm']) + datetime.timedelta(seconds=(time.time() - c['real']) * c['speed'])
def normal():
    try: return json.loads((ROOT / 'system/work/machine-clock.json').read_text())['speed'] == 1
    except (OSError, ValueError, KeyError): return False
def held(day):
    """Does the director hold the clock, or is it to stop on this day? Then the customers come at their own time and not one straight after the other."""
    try: c = json.loads((ROOT / 'system/work/clock-control.json').read_text())
    except (OSError, ValueError): return False
    return c.get('director') or (c.get('stop') or '')[:10] == day
def hours(day, n):
    """When the N customers of one counter come: 08:30 to 12:30 and 14:00 to 16:00, on Thursdays to 18:00; most of them before noon (assumed)."""
    r = random.Random(f'{day}/{n}'); d = datetime.datetime.fromisoformat(day); late = 18 if d.weekday() == 3 else 16
    return sorted(d + datetime.timedelta(hours=r.uniform(8.5, 12.5) if r.random() < .65 else r.uniform(14, late)) for _ in range(n))
def mixed(rows, seed):
    """The books list withdrawals first and deposits last; the customers come mixed (from September 1977). What one account does stays in its order, because the refusals depend on it."""
    if seed < '1977-08-02': return rows
    order = [x[0] for x in rows]; random.Random(seed).shuffle(order); own = collections.defaultdict(list)
    for x in rows: own[x[0]].append(x)
    return [own[k].pop(0) for k in order]
def play(d, day, *files):
    # all places are switched on before the program opens: OS/360 asks the operator about every dark one, and with 14 counters that took longer than Lending waited (6 September 1976)
    import books; P = places(); n = len(P) - 1; f = open(d / 'told.jsonl', 'a'); lock = threading.Lock(); bad = []; count = collections.Counter()
    def tell(**x):
        with lock: f.write(json.dumps({'at': round(time.time(), 3), **x}) + '\n'); f.flush()
    num = {x['account']: x['new_number'] for x in books.read(books.BANK / 'new-numbers.csv')}; T = [Terminal(NAME(i + 1)) for i in range(n + 1)]; time.sleep(1); (d / 'seated').touch(); [x.wait(5) for x in T]; t = T[n]; mine = [x for x in books.read(books.BANK / 'blocks.csv') if day in (x['from'], x['until'])]
    entered = {x['account'] for x in map(json.loads, open(d / 'told.jsonl')) if x['what'] == 'block'}; first = min(json.loads(os.environ.get('LIVE_DAYS', f'["{day}"]')))
    for pair, kinds in ((CHECKS, 'S'), (LEND, 'DK')):
        rows = [x for x in mine if x['kind'] in kinds and (x['from'] == day or x['kind'] == 'D' and x['from'] >= first)]
        rows = [x for x in rows if num[x['account']] not in entered]
        if not rows: continue
        on(t, pair[0])
        for x in rows:
            new = x['from'] == day; art = 'F' if not new else {'S': 'C', 'D': 'V', 'K': 'K'}[x['kind']]; many = int(x['to_no']) - int(x['from_no']) + 1 if x['kind'] == 'S' else 1
            t.key('pf9'); t.fill(5, num[x['account']], 8); t.fill(7, art + (str(many) if many > 1 else ''), 3); t.fill(9, x['from_no'], 8); t.fill(11, pair[1], 4); t.fill(13, secret()[pair[1]], 6); t.key('enter'); m = t.line(22).strip(); count[f'block {art}'] += 1
            tell(place=n + 1, what='block', s=0, n=t.n, account=num[x['account']], art=art, check=x['from_no'], message=m); m.startswith('EINGETRAGEN,') or bad.append((x['account'], art, m))
        t.key('pf3')
    todo = [[] for _ in range(n)]; done = collections.Counter(x['place'] for x in map(json.loads, open(d / 'told.jsonl')) if x['what'] in ('posting', 'refused')); gone = []      # done: before the machine was switched off in the middle of the day
    for p in files:
        for l in open(p): x = l.split(); todo[int(x[0][:7]) % n].append(x)
    todo = [mixed(x, f'{day}/{i}') for i, x in enumerate(todo)]
    def counter(i):
        t = T[i]; who = tellers(P[i][2][:2]); on(t, who[i % len(who)]); mark = ROOT / 'system/work/counters-open'; i or mark.write_text(str(os.getpid()))      # now the clock may run faster
        for at, (k, sign, v, check, ok) in list(zip(hours(day, len(todo[i])), todo[i]))[done[i + 1]:]:
            while held(day) and bank_time() < at: time.sleep(.3)
            t.slow = normal() and held(day) and bank_time() - at < datetime.timedelta(minutes=2)      # somebody may watch (watch.py); not while customers wait
            v = int(v); t.fill(5, k, 8); t.fill(7, '', 11); t.fill(9, '', 8); ask = t.key('enter')
            if 'SALDO' not in t.line(14): bad.append((k, 'no such account', t.line(22))); continue
            t.fill(7, german(v), 11); check != '-' and t.fill(9, check, 8); sec = t.key('pf5' if sign == '+' else 'pf6'); m = t.line(22).strip(); count[ok, sign] += 1
            tell(place=i + 1, what='posting' if m == 'GEBUCHT' else 'refused', s=round(sec or 99, 3), ask=round(ask or 99, 3), n=t.n, account=k, amount=v, message=m, number=int(t.line(19)[20:27]) if m == 'GEBUCHT' else None, balance=money(t.line(14)[20:40]))
            i == 0 and m == 'GEBUCHT' and not (d / 'bild').exists() and (d / 'bild').write_text('\n'.join(t.line(j) for j in range(1, 25)))      # one screen for the demonstration, the name is taken out there
            m.startswith(SAYS[ok]) or bad.append((k, sign, v, check, ok, m))
        t.key('pf3')
    def safe(i):
        try: counter(i)
        except OSError as e: gone.append((P[i][2], repr(e)[:100]))
        except Exception as e: bad.append((P[i][2], repr(e)[:300])); print('COUNTER STANDS STILL', bad[-1], flush=True)      # at once, not only in the evening
    th = [threading.Thread(target=safe, args=(i,)) for i in range(n)]; [x.start() for x in th]; [x.join() for x in th]
    if gone and not bad: print(len(gone), 'lines broken:', gone[0]); sys.exit(3)
    while held(day) and bank_time() < datetime.datetime.fromisoformat(day + ' 18:00'): time.sleep(.5)      # the counters stay open until the evening
    bad += gone; print(day, 'at the counters:', *(f'{v} {k if isinstance(k, str) else ("paid in" if k[1] == "+" else "paid out") + ("" if k[0] == "J" else ", refused " + k[0])};' for k, v in sorted(count.items(), key=str)), len(bad), 'not as in the books', *bad[:5]); sys.exit(bool(bad))
def stop(d):
    t = Terminal(NAME(len(places()))); on(t, OPERATOR); t.fill(5, 'SCHLUSS', 8); print('closing' if t.key('pf3', 10) is not None else 'no answer')
def blocks(d, deck, listing):
    key = lambda l: l.ljust(80)[:25]; want = collections.Counter(key(l.rstrip('\n')) for l in open(deck)); got = collections.Counter(key(l.rstrip('\n')) for l in open(listing, encoding='latin-1') if re.match(r'\d{8}[SDK].{16}\d{12} *$', l.rstrip('\n').ljust(80)))
    print(sum(want.values()), 'blocks,', 'as in the books' if want == got else f'WRONG missing {list((want - got).items())[:3]} too many {list((got - want).items())[:3]}'); sys.exit(want != got)
if __name__ == '__main__': a = sys.argv; Path(a[2]).mkdir(parents=True, exist_ok=True); globals()[a[1]](Path(a[2]), *a[3:])
