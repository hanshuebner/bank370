#!/usr/bin/env python3
"""A day at the counters and its evening, worked out a second time from the journal, the orders and the blocks alone (trials and rehearsal).
evening_check.py opening DIR LISTING [BLOCKS]       the accounts as the counters got them (job kkont) as DIR/konten for load.py, and compared with what is there from load.py accounts; BLOCKS: blocks.want of the day before, its stopped checks go into DIR/karten
evening_check.py plan DIR DAY LAST ORDERS SOLL BLOCKS ACCOUNTS CARDS   from DIR/list (job klist): DIR/w1 for system/giro/parallel.sh (NACHLAUF=1 TEST=1), DIR/savings.deck and DIR/savings.want, DIR/blocks.want.
   DAY, LAST: YYYY-MM-DD; ORDERS: an auftrag file of evenings.py; SOLL: every current account on the evening LAST; BLOCKS: the deck of that evening; ACCOUNTS: how many are in the master file; CARDS: a savings deck, its deposits are used
evening_check.py blocks DIR LISTING                 the blocks of the evening (job kkont KASSE.SPERRE(0))
evening_check.py savings DIR PUNCH                  every savings account after the evening (punched SPARALT)"""
import collections, datetime as dt, re, sys
from pathlib import Path
from load import signed, unsigned
def journal(d):
    j = {}
    for l in open(d / 'list', encoding='latin-1'):
        if 'JRN*' in l: x = l[l.index('JRN*') + 4:].rstrip('\n').ljust(100); j[int(x[6:13])] = x
    assert sorted(j) == list(range(1, len(j) + 1)); return [j[n] for n in sorted(j)]
def dm(v): s = f'{abs(v):,}'; return f'{abs(v) // 100:,}'.replace(',', '.') + f',{abs(v) % 100:02d}' + ('-' if v < 0 else '')
def opening(d, listing, blocks=None):
    if blocks:
        q = [l for l in (d / 'karten').read_text().splitlines() if l[0] != 'S']
        (d / 'karten').write_text('\n'.join(q + sorted({'S' + l[:8] + l[9:25] for l in open(blocks) if l[8] == 'S'})) + '\n')
    b = {}
    for l in open(listing, encoding='latin-1'):
        l = l.rstrip('\n').ljust(80)
        if re.match(r'\d{8}[SG] [ VK]\d\d\d{12}', l): b[l[:8]] = l[:13] + signed(unsigned(l[13:26]), 13) + f'{unsigned(l[26:37]):011d}{unsigned(l[37:48]):011d}' + l[48:80]
    a = {r[:8]: r.ljust(80) for r in (d / 'konten').read_text().splitlines()}
    # the withdrawals of the last thirty days are only on the machine
    bad = [k for k in a.keys() | b.keys() if k not in a or k not in b or a[k][:37] != b[k][:37] or a[k][48:71] != b[k][48:71]]
    print(len(b), 'accounts at the counters, total', sum(unsigned(r[13:26]) for r in b.values()), ',', len(bad), 'different from the books', *[(a.get(k), b.get(k)) for k in bad[:3]]); (d / 'konten').write_text('\n'.join(b[k].rstrip() for k in sorted(b)) + '\n'); sys.exit(bool(bad))
def plan(d, day, last, orders, soll, blocks, count, cards):
    j = journal(d); day6, tt = day[2:].replace('-', ''), day[8:] + day[5:7] + day[2:4]; y, m = int(day[:4]), int(day[5:7]) + 6; half = f'{(y + (m > 12)) % 100:02d}{(m - 1) % 12 + 1:02d}{day[8:]}'
    rows = [(l[:8], l[8], l[9:17], l[17:25], l[25:31], l[31:37]) for l in (x.rstrip('\n').ljust(80) for x in open(blocks)) if l[31:37] > day6]
    for x in j:
        art, k, no, n = x[25], x[26:34], x[34:42], unsigned(x[42:53])
        if art == 'C': rows.append((k, 'S', no, f'{int(no) + n // 100 - 1:08d}', day6, half))
        if art in 'VK': rows.append((k, 'D' if art == 'V' else 'K', ' ' * 8, ' ' * 8, day6, '991231'))
        if art == 'F': rows = [r for r in rows if r[0] != k or r[1] == 'S']
        if art == 'G': rows = [r for r in rows if r[0] != k or r[1] != 'S' or not r[2] <= no <= r[3]]
    rows = sorted(dict.fromkeys(rows), key=lambda r: r[0]); (d / 'blocks.want').write_text(''.join(''.join(r) + '\n' for r in rows))
    bal = {l[:8]: unsigned(l[8:21]) for l in open(soll)}; start = {r[:8]: r for r in (d / 'konten').read_text().splitlines()}; live = {k for k, r in start.items() if r[8] == 'G'}; limit = {k: int(start[k][26:37]) for k in live}
    full = {r[0] for r in rows if r[1] == 'K'}; nodebit = {r[0] for r in rows if r[1] == 'D'}; stop = collections.defaultdict(list); [stop[r[0]].append((r[2], r[3])) for r in rows if r[1] == 'S']
    was = sum(bal.values()); keep = []; todo = []
    for l in open(orders):
        l = l.rstrip('\n').ljust(80); a, b = l[10:18].strip(), l[18:26].strip()
        if any(k and k not in live for k in (a, b)): continue
        keep.append(l.rstrip()); todo.append((l[8:10], a, b, int(l[26:37]), l[37], l[38:46].strip()))
    for x in j:
        if x[25] in '+-' and x[79 + 4] == 'G': k = x[26:34]; plus = x[25] == '+'; todo.append(('01' if plus else '13' if x[34:42].strip() else '07', '' if plus else k, k if plus else '', unsigned(x[42:53]), 'F', x[34:42].strip()))
    out = collections.Counter(); late = []; lost = 0
    def why(art, a, b, must, no, free, stage):
        if free: return ''
        k = a or b; w = ''
        if no and any(x <= no <= y for x, y in stop.get(k, ())): w = 'V'
        if a and b in full: w = 'E'
        if k in full or k in nodebit and (stage == 3 or stage == 2 and art != '11'): w = 'S'
        return w
    def refuse(w, v): nonlocal lost; out[w] += 1; lost += v
    staged = []
    for t in todo:
        art, a, b, v, must, no = t; free = must == 'F' or art in ('17', '20', '22'); staged.append((1 if not a else 3 if not (must == 'J' or free) or art == '11' and v > 30000 else 2, free, t))
    for s in (1, 2, 3):
        for stage, free, (art, a, b, v, must, no) in staged:
            if stage != s: continue
            w = why(art, a, b, must, no, free, stage) or ('D' if s == 3 and bal[a] - v < -limit[a] else '')
            if w: refuse(w, v)
            elif s == 1: bal[b] += v
            else:
                bal[a] -= v
                if b: late.append((b, v))
    for b, v in late: bal[b] += v
    w1 = d / 'w1'; w1.mkdir(exist_ok=True); (w1 / 'auftrag1').write_text('\n'.join(keep) + '\n'); (w1 / 'aender1').write_text(''); (w1 / 'soll').write_text(''.join(f'{k}{signed(v, 13)}\n' for k, v in sorted(bal.items())))
    (w1 / 'plan').write_text(f"evening 1 {day} {last} orders {len(keep)} standing 0 0,00 unpaid {sum(out.values())} {dm(lost)} old {dm(was)} new {dm(sum(bal.values()))} cards 0 refused 0 accounts {count} day-of-month 1 N blocked {out['S']} receiver {out['E']} stopped {out['V']} journal\n"); print((w1 / 'plan').read_text(), end='')
    # savings: the deposits of an older deck with today's date, and the journal
    save = {k: unsigned(r[13:26]) for k, r in start.items() if r[8] == 'S'}; packs = collections.defaultdict(list); b = 0
    for l in open(cards):
        l = l.rstrip('\n')
        if l[0] == 'B': b = int(l[1:3])
        elif l[0].isdigit() and l[8] == 'E' and l[:8] in save: packs[b].append(l[:24] + tt); save[l[:8]] += int(l[9:18])
    with open(d / 'savings.deck', 'w') as f:
        print(':READ STAPEL DATEN A1', file=f)
        for b in range(1, 16): print(f'B{b:02d}{tt}{len(packs[b]):04d}{sum(int(c[9:18]) for c in packs[b]):011d}{0:011d}', *packs[b], sep='\n', file=f)
    n = 0
    for x in j:
        if x[25] in '+-' and x[83] == 'S': n += 1; save[x[26:34]] += unsigned(x[42:53]) * (1 if x[25] == '+' else -1)
    (d / 'savings.want').write_text(''.join(f'{k} {v}\n' for k, v in sorted(save.items()))); print('savings:', sum(map(len, packs.values())), 'cards,', n, 'at the counters, new total', dm(sum(save.values()))); print('blocks tonight', len(rows), collections.Counter(r[1] for r in rows))
def blocks(d, listing):
    want = collections.Counter(l.rstrip('\n') for l in open(d / 'blocks.want')); got = collections.Counter(l.rstrip('\n').ljust(80)[:37] for l in open(listing, encoding='latin-1') if re.match(r'\d{8}[SDK].{16}\d{12} *$', l)); print(sum(want.values()), 'blocks,', 'as expected' if want == got else f'WRONG {list((want - got).items())[:3]} {list((got - want).items())[:3]}'); sys.exit(want != got)
def savings(d, punch):
    want = {a: int(b) for a, b in (l.split() for l in open(d / 'savings.want'))}; got = {l.lstrip('\f')[:8]: unsigned(l.lstrip('\f')[16:27]) for l in open(punch, encoding='latin-1') if re.match(r'\f?\d{8}', l) and len(l) > 60}
    bad = [k for k in want if got.get(k) != want[k]] + [k for k in got if got[k] and k not in want]; print(len(want), 'savings accounts,', len(bad), 'different', [(k, want.get(k), got.get(k)) for k in bad[:4]]); sys.exit(bool(bad))
if __name__ == '__main__': a = sys.argv; globals()[a[1]](Path(a[2]), *a[3:])
