#!/usr/bin/env python3
"""A closed month of the current accounts as the document reader and the branches deliver it, evening by evening, and what must come out.
Usage: evenings.py YYYY-MM DIR [conv] [test]. DIR/w1, w2 ... one directory per week (tape.py writes each on a tape): plan, auftragN, aenderN, in the first one dauer
(the standing orders of the month), in the last one soll. conv: also stamm in the first one, the accounts at the conversion before this month. test: a month before April 1975 with
the rule of the machine; then soll comes from settle_machine and not from the books."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import *
from figures import tag, opening
import movements
month, out = sys.argv[1], Path(sys.argv[2]); test = 'test' in sys.argv; y, m = int(month[:4]), int(month[5:]); assert test or month >= '1975-04'
acc, cust, seed = accounts(), customers(), clock()['seed']; num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; off = [o['office'] for o in read(BANK / 'offices.csv')]
giro = lambda k: k in acc and acc[k]['product'] in ('GP', 'GB'); when = {x['account']: x['month'] for x in read(BANK / 'closures.csv')}; gone = {k for k, v in when.items() if v < month}
base = {x['account']: int(x['closing_pf']) for x in read([p for p in months() if p.stem < month][-1])}; start = {k: v for k, v in base.items() if giro(k) and k not in gone}
desk = collections.Counter()
for t in read(BANK / f'counter/{month}.csv'): desk[t['account']] += int(t['credit_pf']) - int(t['debit_pf'])
for k, v in desk.items(): base[k] = base.get(k, 0) + v
old = {k: a for k, a in acc.items() if a['opened'][:7] < month}; loans = {}; part = {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}
for k, a in old.items():
    if a['product'] in part and k not in gone: loans.setdefault(a['customer'], {})[k] = min(-base[k], round(int(a['original_pf']) * part[a['product']] / 100) * 100) if base.get(k, 0) < 0 else 0
items, _ = movements.month_items(month, base, old, cust, gone, loans, seed); keep = {k: base[k] for k in start}
rules = month >= '1976-04'; posts, back, end = movements.settle_blocks(month, items, keep, acc, cust, seed) if rules else movements.settle_machine(items, keep, acc)
closing = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{month}.csv')}
first = dt.date(y, m, 1); days = [d for d in (first + dt.timedelta(i) for i in range(31)) if d.month == m and business_day(d)]
assert {i.day for i in items if i.pf > 0} <= set(days)
def card(k, what, rest=''): return f'{num[k]}{what}{rest}\n'
cards, orders, own = (collections.defaultdict(list) for _ in range(3)); net = collections.Counter()
for k, v in desk.items():
    if k in start: orders[days[0]].append(('EINZAHLUNG' if v > 0 else 'AUSZAHLUNG', k if v < 0 else None, k if v > 0 else None, abs(v), True)); net[days[0]] += v
for k, a in acc.items():                                    # opened in this month
    if giro(k) and a['opened'][:7] == month:
        d = opening(a) if not test else next_business_day(dt.date.fromisoformat(a['opened']) - dt.timedelta(1))
        cards[d].append((num[k], 'N', f"{off.index(a['office']) + 1:02d}{a['product'][1]}{ascii_(cust[a['customer']]['name'])[:30]:30}{int(a['limit_pf'] or 0):011d}", k, d))
new = {c[3]: c[4] for l in cards.values() for c in l}; rows = {x['account']: x for x in read(BANK / f'months/{month}.csv') if x['account'] in new}
fees = {x['account']: x for x in read(BANK / f'closings/{y}-Q{m // 3}.csv')} if m % 3 == 0 and not test else {}
for k, d in new.items():
    v = int(rows[k]['closing_pf']) - (int(fees[k]['interest_paid_pf']) - int(fees[k]['interest_charged_pf']) - int(fees[k]['fees_pf']) if k in fees else 0)
    orders[d].append(('EINZAHLUNG', None, k, v, True)); net[d] += v; end[k] = v
# An account closed tonight: its last orders were seen by the branch before the rest was paid out, so they must be paid like the rest itself
last = {k for k, v in when.items() if v == month and giro(k)}; sent_back = {id(i) for i in back}
seq = collections.Counter(); extra = {}; desk_ = collections.defaultdict(list)
for i in items:
    if i.pf <= 0 or not (i.debit or i.credit): continue
    if i.desk and str(i.day) in movements.LIVE: desk_[i.day].append((i.debit or i.credit, '-' if i.debit else '+', i.pf, i.no, i.desk)); continue      # comes from the journal of the counters
    if i.desk not in ('', 'J'): continue
    if i.kind == 'DAUERAUFTRAG' and i.debit and not i.must: seq[i.debit] += 1; own[i.day].append((i.debit, seq[i.debit], i.credit, i.pf))
    else: extra[i.day, len(orders[i.day])] = ('F' if i.free else '', i.no); orders[i.day].append((i.kind, i.debit, i.credit, i.pf, i.must or (i.debit in last and i.day == days[-1] and id(i) not in sent_back)))
for k in [k for k, v in when.items() if v == month and giro(k)]:      # closed: what is left is paid out on the last evening
    cards[days[-1]].append((num[k], 'S', '', k, days[-1])); v = end[k]
    if v: orders[days[-1]].append(('AUSZAHLUNG', k, None, v, True)); net[days[-1]] -= v; end[k] = 0
for d, k, c, b, _ in posts: net[d] += c - b
unpaid = collections.defaultdict(list)
for i in back: unpaid[i.day].append(i.pf)
out.mkdir(parents=True, exist_ok=True); total = sum(start.values())
if 'conv' in sys.argv:
    (out / 'w1').mkdir(exist_ok=True)
    with open(out / 'w1/stamm', 'w') as f:
        for k in sorted(start, key=num.get): f.write(f"{num[k]}{off.index(acc[k]['office']) + 1:02d}{acc[k]['product'][1]}O{ascii_(cust[acc[k]['customer']]['name'])[:30]:30}{signed(start[k], 13)}{signed(int(acc[k]['limit_pf'] or 0), 11)}{y % 100 * 360 + (m - 1) * 30:05d}\n")
per = collections.defaultdict(collections.Counter); stand = {**start, **{k: 0 for k, v in when.items() if giro(k) and '1975-04' <= v < month}}      # every account evening by evening, for the days at the counters
for d, k, c, b, _ in posts: per[d][k] += c - b
for k, v in desk.items():
    if k in start: per[days[0]][k] += v
for k, d in new.items(): per[d][k] += 0
for d, l in orders.items():
    for what, a, b, v, must in l:
        if what == 'EINZAHLUNG' and b in new and new[b] == d and must: per[d][b] += v
count = len(start) + sum(giro(k) and '1975-04' <= v < month for k, v in when.items()); before = next(d for d in (days[0] - dt.timedelta(i) for i in range(1, 9)) if business_day(d)); weeks = []
for n, d in enumerate(days, 1):
    key = str(d) if str(d) in movements.LIVE else d.isocalendar()[:2]      # a day at the counters is a tape of its own: its evening must be over before the next morning
    if not weeks or weeks[-1][0] != key: weeks.append((key, [])); (out / f'w{len(weeks)}').mkdir(exist_ok=True)
    w, plan = out / f'w{len(weeks)}', weeks[-1][1]; i = len([l for l in plan if l.startswith('evening')]) + 1
    (w / f'aender{i}').write_text(''.join(f'{a}{b}{c}\n' for a, b, c in sorted(c[:3] for c in cards[d]))); count += sum(c[1] == 'N' for c in cards[d])
    with open(w / f'auftrag{i}', 'w') as f:
        for v, (what, a, b, pf, must) in enumerate(orders[d], 1): f.write(f"{v:08d}{KINDS.index(what) + 1:02d}{num.get(a, '') if a else '':8}{num.get(b, '') if b else '':8}{pf:011d}{extra.get((d, v - 1), ('', ''))[0] or ('J' if must else 'N')}{extra.get((d, v - 1), ('', ''))[1]}\n")
    if rules:                                                   # the deck of all blocks that hold tonight: stopped checks, no debits, everything
        (w / f'sperre{i}').write_text(''.join(sorted(f"{num[x['account']]}{x['kind']}{x['from_no']:8}{x['to_no']:8}{x['from'][2:].replace('-', '')}{x['until'][2:].replace('-', '')}".rstrip() + '\n' for x in movements.settle_blocks.rows if x['from'] <= str(d) < x['until'] and x['account'] in num)))
    if str(d) in movements.LIVE: (w / 'kasse').write_text(''.join(f'{num[k]} {s} {v} {c or "-"} {ok}\n' for k, s, v, c, ok in desk_[d]))
    for k, v in per[d].items(): stand[k] = stand.get(k, 0) + v
    if str(d) in movements.LIVE: (w / 'soll').write_text(''.join(f'{num[k]}{signed(stand[k], 13)}\n' for k in sorted(stand, key=num.get)))
    was = total; total += net[d]
    plan.append(f"evening {i} {d} {before} orders {len(orders[d])} standing {len(own[d])} {dm(sum(o[3] for o in own[d]))} unpaid {len(unpaid[d])} {dm(sum(unpaid[d]))} old {dm(was)} new {dm(total)} cards {len(cards[d])} refused 0 accounts {count} day-of-month {n} {'J' if d == days[-1] else 'N'}" + (' blocked {S} receiver {E} stopped {V} fees {fee} returned {return} late {late}'.format(**{k: movements.settle_blocks.counts[d][k] for k in ('S', 'E', 'V', 'fee', 'return', 'late')}) if rules else '') + (' journal' if str(d) in movements.LIVE else '')); before = d
if m % 3 == 0 and not test: weeks[-1][1].append(f"closing {days[-1]} credit {dm(sum(int(x['interest_paid_pf']) for x in fees.values()))} debit {dm(sum(int(x['interest_charged_pf']) for x in fees.values()))} fees {dm(sum(int(x['fees_pf']) for x in fees.values()))} new {dm(sum(int(x['new_balance_pf']) for x in fees.values()))}")
assert total == sum(end.values())
want = dict(end) if test else {k: closing[k] for k in end}
if not test:
    bad = [k for k in end if end[k] != closing[k] - (int(fees[k]['interest_paid_pf']) - int(fees[k]['interest_charged_pf']) - int(fees[k]['fees_pf']) if k in fees else 0)]; assert not bad, (len(bad), bad[:4])
    want.update({k: 0 for k, v in when.items() if giro(k) and '1975-04' <= v < month})
(out / 'w1/dauer').write_text(''.join(f"{a}{b:02d}{c:8}{v:011d}{d.day:02d}{d:%y%m}{d:%y%m}\n" for a, b, c, v, d in sorted((num[a], b, num.get(c, '') if c else '', v, d) for d, l in own.items() for a, b, c, v in l)))
(out / f'w{len(weeks)}/soll').write_text(''.join(f'{num[k]}{signed(want[k], 13)}\n' for k in sorted(want, key=num.get)))
for j, (_, plan) in enumerate(weeks, 1): (out / f'w{j}/plan').write_text('\n'.join(plan) + '\n'); print(f'week {j}\n' + '\n'.join(plan))
