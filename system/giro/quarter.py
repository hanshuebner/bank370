#!/usr/bin/env python3
"""Several evenings of the current accounts with the end of a quarter in the middle, and what must come out.
Usage: quarter.py DIRECTORY CLOSING-DAY DAY...     e.g. quarter.py DIR 1974-09-30 1974-09-27 1974-09-30 1974-10-01 1974-10-02
Writes stamm, dauer (standing orders), soll (every account at the end), plan, and per evening auftragN and aenderN (changes of accounts). The figures for the
interest are counted here day by day; GIROBUCH counts them from movement to movement. Changes are invented: 20 new accounts, 20 limits, 5 accounts closed, 4 wrong cards."""
import collections, datetime as dt, random, sys
from pathlib import Path
from data import *
RATE_IN, RATE_OUT, BASE_P, BASE_B, ITEM_P, ITEM_B = 50, 1100, 300, 1200, 0, 30        # percent times 100, pf
half = lambda n, d: (2 * n + d) // (2 * d)
def tag(d): return d.year % 100 * 360 + (d.month - 1) * 30 + min(d.day, 30)
if __name__ == '__main__':
    out, close = Path(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]); days = [dt.date.fromisoformat(x) for x in sys.argv[3:]]; out.mkdir(parents=True, exist_ok=True); r = random.Random(1974)
    acc, cust, gone = accounts(), customers(), closed(); num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; off = [o['office'] for o in read(BANK / 'offices.csv')]
    items = {}
    for month in sorted({f'{d:%Y-%m}' for d in days}):
        prev = [m for m in months() if m.stem < month][-1]; base = {x['account']: int(x['closing_pf']) for x in read(prev)}; loans = collections.defaultdict(dict)
        for k, a in acc.items():
            if a['product'] in ('PL', 'BL', 'ML') and base.get(k, 0) < 0: loans[a['customer']][k] = min(-base[k], round(int(a['original_pf']) * {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}[a['product']] / 100) * 100)
        items[month], _ = month_items(month, base, acc, cust, gone, loans, clock()['seed'])
        if month == f'{days[0]:%Y-%m}':
            bal = {k: v for k, v in base.items() if k in acc and acc[k]['product'] in ('GP', 'GB') and k not in gone and k in num}
            before = [i for i in items[month] if i.day < days[0]]; bal.update({k: v for k, v in settle(before, bal, acc)[2].items() if k in bal})
    kind = {k: acc[k]['product'][1] for k in bal}; lim = {k: int(acc[k]['limit_pf'] or 0) for k in bal}; name = {k: ascii_(cust[acc[k]['customer']]['name'])[:30] for k in bal}
    fresh = r.sample(sorted(bal, key=num.get), 20); start = {k: v for k, v in bal.items() if k not in fresh}          # these twenty come in by card on the first evenings
    for k in r.sample(sorted(start), 4): start[k] = 0                 # so that there is something to close
    held = dict(start); first = tag(days[0]) - 1; at = {k: first for k in held}; day_in, day_out, count = (collections.Counter() for _ in range(3))
    with open(out / 'stamm', 'w') as f:
        for k in sorted(held, key=num.get): f.write(f"{num[k]}{off.index(acc[k]['office']) + 1:02d}{kind[k]}O{name[k]:30}{signed(held[k], 13)}{signed(lim[k], 11)}{first:05d}\n")
    standing, plan, dead, before = [], [], set(), days[0] - dt.timedelta(1)
    seq = collections.Counter()
    for n, d in enumerate(days, 1):
        cards = []
        for k in fresh[(n - 1) * 5:n * 5]: held[k] = 0; at[k] = tag(d); cards.append((num[k], 'N', f"{off.index(acc[k]['office']) + 1:02d}{kind[k]}{name[k]:30}{lim[k]:011d}"))
        for k in r.sample(sorted(k for k in held if k not in fresh and k not in dead), 5): lim[k] += 50000; cards.append((num[k], 'L', f"{'':33}{lim[k]:011d}"))
        zero = [k for k in sorted(held) if held[k] == 0 and k not in dead and k not in fresh][:2]
        for k in zero: dead.add(k); lim[k] = 0; cards.append((num[k], 'G', ''))
        rich = next(k for k in sorted(held, key=num.get) if held[k] > 0 and num[k] not in {c[0] for c in cards}); cards.append((num[rich], 'G', '')); wrong = 1      # refused: not zero
        if n == 1: cards += [('10000002', 'L', f"{'':33}{0:011d}"), (num[rich], 'N', f"01P{'DOPPELT':30}{0:011d}"), (num[rich], 'Q', '')]; wrong = 4      # no such account, exists, unknown kind
        (out / f'aender{n}').write_text(''.join(f'{a}{b}{c}\n' for a, b, c in sorted(cards)))
        today = [i for i in items[f'{d:%Y-%m}'] if i.day == d and i.pf > 0]; orders, own = [], []
        ok = lambda k: k is None or k in held or k not in acc or acc[k]['product'] not in ('GP', 'GB')
        for i in today:
            gives, gets = i.debit if i.debit in held or i.debit in bal else None, i.credit if i.credit in held or i.credit in bal else None
            if any(k and (k not in held or k in dead) for k in (gives, gets)): continue              # not opened yet or closed: left out of the test
            if not gives and not gets: continue
            if i.kind == 'DAUERAUFTRAG' and gives and not i.must and d == days[-1 if n == len(days) else n - 1]:
                seq[gives] += 1; standing.append((num[gives], seq[gives], num.get(gets, '') if gets else '', i.pf, d.day, f'{d:%y%m}', f'{d:%y%m}')); own.append((gives, seq[gives], gets, i.pf))
            else: orders.append((len(orders) + 1, i.kind, gives, gets, i.pf, i.must))
        own.sort(key=lambda t: (num[t[0]], t[1])); all_ = orders + [(50000001 + j, 'DAUERAUFTRAG', a, c, v, False) for j, (a, _, c, v) in enumerate(own)]
        for k in held:                                 # the old balance counted until this evening
            t = tag(d) - at[k]; (day_in if held[k] > 0 else day_out)[k] += abs(held[k]) * t; at[k] = tag(d)
        now, back = evening({k: held[k] for k in held}, lim, all_); unpaid = {o[0] for o in back}
        for o in all_:
            if o[0] in unpaid: continue
            for k in (o[2], o[3]):
                if k: count[k] += 1
        old = sum(held.values()); held = now
        with open(out / f'auftrag{n}', 'w') as f:
            for v, what, a, b, pf, must in orders: f.write(f"{v:08d}{KINDS.index(what) + 1:02d}{num.get(a, ''):8}{num.get(b, ''):8}{pf:011d}{'J' if must else 'N'}\n")
        plan.append(f'evening {n} {d} {before} orders {len(orders)} standing {len(own)} {dm(sum(o[3] for o in own))} unpaid {len(back)} {dm(sum(o[4] for o in back))} old {dm(old)} new {dm(sum(held.values()))} cards {len(cards)} refused {wrong} accounts {len(held)} day-of-month {sum(business_day(d.replace(day=t)) for t in range(1, d.day + 1))} {'J' if next_business_day(d).month != d.month else 'N'}'); before = d
        if d == close:
            s = collections.Counter()
            for k in held:
                if k in dead: continue
                a, b, g = half(day_in[k] * RATE_IN, 3600000), half(day_out[k] * RATE_OUT, 3600000), (BASE_B + count[k] * ITEM_B) if kind[k] == 'B' else BASE_P + count[k] * ITEM_P
                held[k] += a - b - g; s['in'] += a; s['out'] += b; s['fee'] += g
            day_in.clear(); day_out.clear(); count.clear(); plan.append(f"closing {d} credit {dm(s['in'])} debit {dm(s['out'])} fees {dm(s['fee'])} new {dm(sum(held.values()))}")
    standing.sort(); (out / 'dauer').write_text(''.join(f'{a}{b:02d}{c:8}{v:011d}{t:02d}{x}{y}\n' for a, b, c, v, t, x, y in standing))
    (out / 'soll').write_text(''.join(f'{num[k]}{signed(held[k], 13)}\n' for k in sorted(held, key=num.get))); (out / 'plan').write_text('\n'.join(plan) + '\n'); print((out / 'plan').read_text())
