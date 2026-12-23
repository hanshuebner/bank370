#!/usr/bin/env python3
"""The statements of one account worked out from the orders and the books alone, to compare with what GIROZWEI printed. A second calculation: nothing of it comes from the archive.
Usage: zweit.py ACCOUNT LISTING EVENINGS-DIR YYYY-MM [EVENINGS-DIR YYYY-MM ...]   (the listing must cover these months; the last statement of a private customer may be outside)
zweit.py same ACCOUNT LISTING ORIGINAL YYYY-MM-DD : the statement of that evening in the second copy against the original print of the evening (qdruck, or the step URSCHR)."""
import collections, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import *
ART = 'EINZAHLUNG,GUTSCHRIFT,LOHN,RENTE,SCHECKEINREICHUNG,AUSLAND EINGANG,AUSZAHLUNG,UEBERWEISUNG,DAUERAUFTRAG,LASTSCHRIFT,EC-SCHECK,VERRECHN.-SCHECK,BARSCHECK,LOHN SAMMEL,FINANZAMT,KRANKENKASSE,RATE,AUSLAND ZAHLUNG,REISEZAHLUNG,RUECKSCHECK,ABSCHLUSS,SCHECKGEBUEHR'.split(',')
def money(v): s = f'{abs(v) // 100:,}'.replace(',', '.') + f',{abs(v) % 100:02d}'; return f'{s:>16}' + ('-' if v < 0 else ' ')
def line(day, text, beleg, v): return f'{day:8}{text:18}{beleg:10}{money(v)}'.rstrip()
def printed(f, account):
    """The statements in a listing: date of the original (second copy only) and its lines, page headings left out."""
    out, on = [], False
    for l in open(f, encoding='latin-1'):
        l = l.rstrip().lstrip('\f'); l = l[1:] if l[:1] in '01-+' else l; m = re.search(r'ZWEITSCHRIFT, URSCHRIFT V\. (\d\d)\.(\d\d)\.(\d\d)', l); body = l.strip()
        if m: day = f'19{m[3]}-{m[2]}-{m[1]}'; continue
        k = re.match(r'KONTO +(\d{8}) .*(AUSZUG|ABRECHNUNG)', body)
        if k: on = k[1] == account; day = locals().get('day'); on and out.append((day, [])); 
        if on and body and (k or re.match(r'(\d\d\.\d\d\. +)?[A-Z]', body)) and not body.startswith(('EBERSBR', 'KONTO     ' + account + '  ANTRAG')) and 'ANTRAG' not in body[:30]: out[-1][1].append(re.sub(' +', ' ', body))
        if on and body.startswith('NEUER SALDO') or on and ' NEUER SALDO' in body: on = False
    return out
if sys.argv[1] == 'same':
    a, want = sys.argv[2], sys.argv[5]; new = [l for d, l in printed(sys.argv[3], a) if d == want]; old = [l for _, l in printed(sys.argv[4], a)]
    print(want, len(new), 'in the second copy,', len(old), 'original,', sum(map(len, old)), 'lines:', 'identical' if new and new == old else 'DIFFERENT'); new == old or print(new, old, sep='\n'); sys.exit(not new or new != old)
account, listing, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; key = next(k for k, n in num.items() if n == account); acc = accounts(); private = acc[key]['product'] == 'GP'; saldo = None; want = []
for eve, month in zip(map(Path, rest[::2]), rest[1::2]):
    prev = [m for m in months() if m.stem < month][-1]; bal = {num[x['account']]: int(x['closing_pf']) for x in read(prev) if x['account'] in num}; lim = {num[k]: int(a['limit_pf'] or 0) for k, a in acc.items() if k in num}
    if saldo is None: saldo = bal[account]
    assert saldo == bal[account], (month, saldo, bal[account]); standing = collections.defaultdict(list)
    for l in open(eve / 'w1/dauer'): standing[int(l[29:31])].append((l[:8], l[10:18].strip(), int(l[18:29])))
    for w in sorted(eve.glob('w*')):
        for i, e in enumerate((l.split() for l in open(w / 'plan') if l.startswith('evening')), 1):
            day = dt.date.fromisoformat(e[2]); part = collections.defaultdict(list); f = w / f'sperre{i}'
            deck = [(l[:8], l[8], l[9:17], l[17:25]) for l in open(f)] if f.exists() else []; whole = {x[0] for x in deck if x[1] == 'K'}; debit = {x[0] for x in deck if x[1] == 'D'}
            def held(n, a, s, h, must, no):       # decision 64: is this order stopped by a block?
                if must == 'F' or a in (17, 20, 22): return False
                return n in whole or h in whole or s in debit and not (a == 11 and must == 'J') or bool(no) and any(x[0] == s and x[1] == 'S' and x[2] <= no <= x[3] for x in deck)
            for l in open(w / f'auftrag{i}'):
                v, a, s, h, pf, must = int(l[:8]), int(l[8:10]), l[10:18].strip(), l[18:26].strip(), int(l[26:37]), l[37]
                if not held(s or h, a, s, h if s else '', must, l[38:46].strip()): part[s or h].append(('1' if not s else '3' if must == 'N' else '2', v, a, h if s else '', pf))
            for b, (s, h, pf) in enumerate(standing[day.day], 50000001):
                if not held(s, 9, s, h, 'N', ''): part[s].append(('3', b, 9, h, pf))
            mine, moves = [], collections.Counter()
            for n, orders in part.items():
                now = bal.get(n, 0)
                for stufe, v, a, h, pf in sorted(orders):
                    if stufe == '3' and now - pf < -lim.get(n, 0): continue
                    x = pf if stufe == '1' else -pf; now += x; moves[n] += x
                    if n == account: mine.append((stufe, v, a, x))
                    if h and stufe != '1':
                        moves[h] += pf
                        if h == account: mine.append(('4', v, a, pf))
            for n, x in moves.items(): bal[n] = bal.get(n, 0) + x
            if mine: want.append((e[2], [('', 'ALTER SALDO', '', saldo)] + [(f'{day:%d.%m.}', ART[a - 1], f'{v:08d}', x) for _, v, a, x in sorted(mine)] + [(f'{day:%d.%m.}', 'NEUER SALDO', '', saldo + sum(x[3] for x in mine))])); saldo += sum(x[3] for x in mine)
            assert saldo == bal.get(account, 0), (e[2], saldo, bal.get(account))
    if int(month[5:]) % 3 == 0:
        c = next(x for x in read(BANK / f'closings/{month[:4]}-Q{int(month[5:]) // 3}.csv') if x['account'] == key); d = f'{day:%d.%m.}'; parts = [('HABENZINSEN', int(c['interest_paid_pf'])), ('SOLLZINSEN', -int(c['interest_charged_pf'])), ('KONTOFUEHRUNG', -int(c['fees_pf']))]
        rows = [(d, 'SALDO', '', saldo)] + [(d, t, '', v) for t, v in parts if v or t == 'KONTOFUEHRUNG']; saldo += sum(v for _, v in parts); want.append((e[2] + 'R', rows + [(d, 'NEUER SALDO', '', saldo)]))
flat = lambda rows: [re.sub(' +', ' ', line(*r)).strip() for r in rows if r[1] not in ('ALTER SALDO', 'NEUER SALDO', 'SALDO')]
got = printed(listing, account); a = [x for _, r in want for x in flat(r)]; b = [x for _, l in got if not (private and 'ABRECHNUNG' in l[0]) for x in l[1:] if not re.search(r'\bSALDO\b', x)]      # a private customer's settlement comes again in the next monthly statement
if private: b = b[len(b) - len(b):]; lead = next((i for i in range(len(b)) if b[i:i + 3] == a[:3]), 0); print('lines before the time asked for:', lead); b = b[lead:]
n = min(len(a), len(b)); wrong = [(x, y) for x, y in zip(a, b) if x != y]; end = [x for _, l in got for x in l if 'NEUER SALDO' in x][-1]
print(account, 'statements', len(got), 'postings expected', len(a), 'printed', len(b), 'different', len(wrong), wrong[:3], '| last balance printed:', end, '| books:', money(saldo).strip())
sys.exit(bool(wrong) or (len(a) != len(b) and not private))
