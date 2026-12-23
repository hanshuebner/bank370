#!/usr/bin/env python3
"""The parallel run of a month: one card deck per evening, with the punching mistakes people make and their correction on the next evening.
Usage: parallel.py YYYY-MM DIRECTORY     writes DIRECTORY/YYYY-MM-DD.deck, plan.csv and end.bal, and the record sim/bank/parallel/YYYY-MM-mistakes.csv
Mistakes (invented, about one in 1,500 cards, the same every time): two digits of the number swapped, two digits of the amount swapped,
a card forgotten, a card punched twice. The machine refuses the first; the others show when bookkeeping compares the totals with the paper books.
None on the last evening, so that the month can be compared.
From July 1974 (or with a third argument "check") the cards lie in packs by branch, each behind a head card with number and totals of the vouchers.
TAGPRUEF finds the mistakes before posting: YYYY-MM-DD.deck is what was punched, YYYY-MM-DD-gut.deck the same after the correction."""
import collections, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'tools'))
from books import *
from daily import month_postings
from movements import COUNTERS, LIVE
month, out = sys.argv[1], Path(sys.argv[2]); CHECK = month >= '1974-07' or sys.argv[3:] == ['check']; out.mkdir(parents=True, exist_ok=True); r = random.Random(f"{clock()['seed']}/{month}/parallel")
acc, off = accounts(), [o['office'] for o in read(BANK / 'offices.csv')]; branch = lambda k: off.index(acc[k]['office']) + 1
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; name = {o['office']: o['name'] for o in read(BANK / 'offices.csv')}
rows = month_postings(month); credit = {x[1]: x[3] for x in rows if x[2] == 'Z'}; rows = [x for x in rows if x[2] != 'Z']      # the year's interest is ZINSEN's work, not a card
days = sorted({x[0] for x in rows}); often = collections.Counter(x[1] for x in rows)
prev = months()[months().index(BANK / f'months/{month}.csv') - 1]
before = {x['account']: int(x['closing_pf']) for x in read(prev)}; paper = sum(v for k, v in before.items() if acc[k]['product'] == 'SP')
def swap(s, first=0):
    """Two neighbours exchanged that are not the same; None if there are none."""
    at = [i for i in range(first, len(s) - 1) if s[i] != s[i + 1]]
    if not at: return None
    i = r.choice(at); return s[:i] + s[i + 1] + s[i] + s[i + 2:]
def card(n, t, v, j, d, k): return f"{n}{t}{0 if t == 'L' else v:09d}{j:06d}{d:%d%m%y}" + (f"{branch(k):02d}{acc[k]['customer'][:6]}" if t == 'N' else '')
late, book, plan = [], [], []; machine = paper; worth = lambda t, v: v if t in 'ENR' else -v
for d in days:
    today = sorted((x for x in rows if x[0] == d), key=lambda x: num[x[1]]); cards, late = late, []
    # deposits and withdrawals at a counter with a screen come from its journal and not as cards (DATE.kasse; system/kasse/week.sh)
    desk = [x for x in today if str(d) in LIVE and x[2] in 'EA' and str(d) >= COUNTERS.get(acc[x[1]]['office'], '9999')]; today = [x for x in today if x not in desk]
    if str(d) in LIVE: (out / f'{d}.kasse').write_text(''.join(f"{num[k]} {'+' if t == 'E' else '-'} {v} - J\n" for _, k, t, v in desk))
    both = sum(worth(t, v) for _, _, t, v in desk); paper += both; machine += both
    refused, raw, fine = 0, [], []
    for j, (_, k, t, v) in enumerate(today, 1):
        n = num[k]; good = (card(n, t, v, j, d, k), (d, k, t, v)); wrong = None; fine.append((branch(k), good[0])); raw.append((branch(k), good[0]))
        if d != days[-1] and often[k] == 1 and t in 'EA' and v >= 1000 and r.random() < 1 / 400:
            wrong = r.choice(('number', 'amount', 'forgotten', 'twice') if t == 'E' else ('number', 'number', 'amount', 'forgotten'))
        c = f'{7 * 10**5 + len(book) + 1:06d}'; note = lambda what, found, diff: book.append([d, name[acc[k]['office']], n, f'{j:06d}', 'deposit' if t == 'E' else 'withdrawal', v, what, found, diff])
        if wrong == 'number' and (m := swap(n)): raw[-1] = (branch(k), card(m, t, v, j, d, k)); cards.append((card(m, t, v, j, d, k), None)); late.append(good); refused += 1; note('two digits of the number swapped', 'refused by the machine', -worth(t, v)); continue
        if wrong == 'amount' and (m := swap(f'{v:09d}', 9 - len(str(v)))) and 0 < int(m) != v and (t == 'E' or int(m) < v):
            m = int(m); raw[-1] = (branch(k), card(n, t, m, j, d, k)); cards.append((card(n, t, m, j, d, k), (d, k, t, m))); back = 'S' if t == 'E' else 'R'
            late += [(card(n, back, m, int(c), d, k), (d, k, back, m)), good]; note('two digits of the amount swapped', 'total of the branch', worth(t, m) - worth(t, v)); continue
        if wrong == 'forgotten': raw.pop(); late.append(good); note('card forgotten', 'number of cards and total of the branch', -worth(t, v)); continue
        cards.append(good)
        if wrong == 'twice': raw.append(raw[-1]); cards.append(good); late.append((card(n, 'S', v, int(c), d, k), (d, k, 'S', v))); note('card punched twice', 'number of cards and total of the branch', worth(t, v))
    if CHECK:                                       # nothing wrong gets as far as posting
        cards = [(c, (d, k, t, v)) for (_, c), (_, k, t, v) in zip(fine, today)]; late = []; refused = len({b for b in range(1, 16) if [c for x, c in raw if x == b] != [c for x, c in fine if x == b]})
        def packs(them):
            for b in range(1, 16):
                f = [c for x, c in fine if x == b]; ein, aus = (sum(int(c[9:18]) for c in f if c[8] in kinds) for kinds in ('EN', 'AV'))
                yield f'B{b:02d}{d:%d%m%y}{len(f):04d}{ein:011d}{aus:011d}'; yield from (c for x, c in them if x == b)
        for end_, them in (('', raw), ('-gut', fine)): (out / f'{d}{end_}.deck').write_text(':READ STAPEL DATEN A1\n' + '\n'.join(packs(them)) + '\n')
        for b in book:
            if b[0] == d: b[7], b[8] = 'the machine, before posting', 0
    paper += sum(worth(t, v) for _, _, t, v in today); machine += sum(worth(*x[1][2:]) for x in cards if x[1])
    if not CHECK: (out / f'{d}.deck').write_text(':READ TAG DATEN A1\n' + '\n'.join(c for c, _ in sorted(cards, key=lambda c: c[0][:8])) + '\n')      # stable: the correction stays before the right card
    plan.append([d, len(cards), refused, paper, machine])
end = {num[x['account']]: int(x['closing_pf']) - credit.get(x['account'], 0) for x in read(BANK / f'months/{month}.csv') if acc[x['account']]['product'] == 'SP'}
assert paper == machine == sum(end.values()), (paper, machine, sum(end.values()))
(out / 'end.bal').write_text(''.join(f'{n} {v}\n' for n, v in sorted(end.items())))
def table(p, head, lines):
    with open(p, 'w', newline='', encoding='utf-8') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(lines)
table(out / 'plan.csv', ['date', 'cards', 'branches_wrong' if CHECK else 'refused', 'paper_pf', 'machine_pf'], plan)
(BANK / 'parallel').mkdir(exist_ok=True)
table(BANK / f'parallel/{month}-mistakes.csv', ['date', 'branch', 'account', 'voucher', 'kind', 'amount_pf', 'mistake', 'found_by', 'difference_pf'], book)
print(month, len(days), 'evenings', sum(p[1] for p in plan), 'cards', len(book), 'mistakes', dict(collections.Counter(b[6] for b in book)), 'end', dm(paper))
