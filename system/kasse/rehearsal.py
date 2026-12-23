#!/usr/bin/env python3
"""The cases of the dress rehearsal (papers/1975-12-31-checks-and-blocks.md), played at four terminals while the others work: rehearsal.py DIR FIRST-PLACE
Theft of checks, attachment, death, a check without cover, bankruptcy; each with what must and what must not go through. Accounts nobody else uses are taken from DIR/konten; they go to DIR/cases, and the postings are in the journal for the second calculation."""
import json, sys, time
from pathlib import Path
from load import *
d, first = Path(sys.argv[1]), int(sys.argv[2]); rows = (d / 'konten').read_text().splitlines(); taken = {json.loads(l).get('account') for l in open(d / 'told.jsonl')} if (d / 'told.jsonl').exists() else set()
stops = {l[1:9] for l in (d / 'karten').read_text().splitlines() if l[0] == 'S'}; bad = 0; out = open(d / 'cases', 'w'); told = open(d / 'told.jsonl', 'a')
free = [r for r in rows if r[8] == 'G' and r[10] == ' ' and r[:8] not in taken | stops and unsigned(r[13:26]) > 200000 and int(r[26:37]) == 0]; five = [free[len(free) * i // 6] for i in range(1, 6)]
T = [Terminal(NAME(first + i)) for i in range(4)]
for i, t in enumerate(T):
    while 'EBERSBRUECKER' not in t.line(1): t.wait(3) or t.key('clear', 5)
    assert signon(t, f'{9000 + first + i}'), t.text()
def say(ok, what, message):
    global bad; bad += not ok; x = f"{'right' if ok else 'WRONG'}  {what}: {message}"; print(x); out.write(x + '\n')
def post(i, r, key, pf, want, what, check=''):
    t = T[i]; no = r[:8]; t.fill(5, no, 8); t.fill(7, '', 11); t.fill(9, '', 8); t.key('enter'); shown = t.line(12) + t.line(13) + t.line(14) + t.line(15) + t.line(16)
    t.fill(7, german(pf), 11); check and t.fill(9, check, 8); t.key('pf5' if key == '+' else 'pf6'); m = t.line(22).strip(); say(m.startswith(want), f'terminal {i + 1}, {what}', m)
    if m == 'GEBUCHT': told.write(json.dumps(dict(place=first + i, at=time.time(), what='posting', s=0, n=t.n, account=no, amount=pf, number=int(t.line(19)[20:27]), balance=money(t.line(14)[20:40]))) + '\n'); told.flush()
    return shown
def block(i, r, art, check, want, what, second='9041'):
    t = T[i]; t.key('pf9'); t.fill(5, r[:8], 8); t.fill(7, art, 3); t.fill(9, check, 8); t.fill(11, second, 4); t.fill(13, TEST[second], 6); t.key('enter'); m = t.line(22).strip(); say(m.startswith(want), f'terminal {i + 1}, {what}', m)
    if not m.startswith('EINGETRAGEN,'): t.key('pf3')
    if 'ANMELDUNG' in t.line(1): assert signon(t, f'{9000 + first + i}')
theft, attach, death, cover, broke = five
post(1, theft, '-', 5000, 'GEBUCHT', 'theft: a check before the telephone call is paid', '30000009')
block(0, theft, 'C10', '30000010', 'NICHT EINGETRAGEN', 'theft: a teller as second person', '9001')
block(0, theft, 'C10', '30000010', 'EINGETRAGEN,', 'theft: ten checks stopped')
for c in ('30000010', '30000015', '30000019'): post(1, theft, '-', 5000, 'NICHT GEBUCHT - SCHECK', f'theft: stolen check {c} at another counter', c)
post(1, theft, '-', 5000, 'GEBUCHT', 'theft: the next number is not stopped', '30000020')
block(2, theft, 'G', '30000015', 'EINGETRAGEN,', 'theft: one check found again and released'); post(3, theft, '-', 5000, 'GEBUCHT', 'theft: the check that was found is paid', '30000015'); post(3, theft, '-', 5000, 'NICHT GEBUCHT - SCHECK', 'theft: its neighbour is not', '30000016')
post(2, attach, '-', 10000, 'GEBUCHT', 'attachment: before it is served'); block(3, attach, 'V', '', 'EINGETRAGEN,', 'attachment: account blocked')
post(2, attach, '-', 10000, 'NICHT GEBUCHT - KONTO', 'attachment: nothing is paid out'); post(2, attach, '+', 25000, 'GEBUCHT', 'attachment: money may come in')
block(3, attach, 'F', '', 'EINGETRAGEN,', 'attachment: settled, account released'); post(1, attach, '-', 10000, 'GEBUCHT', 'attachment: paid out again')
block(0, death, 'V', '', 'EINGETRAGEN,', 'death: account blocked'); post(1, death, '-', 5000, 'NICHT GEBUCHT - KONTO', 'death: the nephew with a power of attorney')
post(1, death, '+', 5000, 'GEBUCHT', 'death: money may come in')
have = unsigned(cover[13:26]); post(2, cover, '-', have + 1, 'NICHT GEBUCHT - BETRAG', 'without cover: one pfennig too much', '40000001'); post(2, cover, '-', have, 'GEBUCHT', 'without cover: everything there is', '40000002'); post(3, cover, '-', 1, 'NICHT GEBUCHT - BETRAG', 'without cover: nothing left')
block(1, broke, 'K', '', 'EINGETRAGEN,', 'bankruptcy: whole account blocked'); post(0, broke, '+', 5000, 'NICHT GEBUCHT - KONTO', 'bankruptcy: no deposit either'); post(0, broke, '-', 5000, 'NICHT GEBUCHT - KONTO', 'bankruptcy: nothing out')
for t in T: t.key('pf3')
print(len(five), 'accounts,', bad, 'wrong'); sys.exit(bool(bad))
