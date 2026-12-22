#!/usr/bin/env python3
"""Split one closed month of the savings accounts into single postings, one list per business day. Usage: daily.py YYYY-MM

The paper bank keeps only totals per account and month. The single amounts and days are drawn (the same every time) so that they
add up to these totals exactly, never overdraw an account, and follow the 2,000 DM rule: what goes beyond it becomes an early
withdrawal. Writes sim/bank/daily/YYYY-MM-savings.csv."""
import datetime as dt, math, random, sys
from books import *
def month_postings(month):
    y, m = map(int, month.split('-')); r = random.Random(f"{clock()['seed']}/{month}/daily")
    days = [d for d in (dt.date(y, m, 1) + dt.timedelta(i) for i in range(31)) if d.month == m and business_day(d)]
    acc, gone = accounts(), {x['account'] for x in read(BANK / 'closures.csv') if x['month'] == month}
    before = {x['account']: int(x['closing_pf']) for x in read(BANK / f'months/{str(dt.date(y, m, 1) - dt.timedelta(1))[:7]}.csv')}
    def split(total, n):
        """n amounts of at least one mark if there is enough."""
        if n < 2: return [total] * n
        w = [r.lognormvariate(0, .5) for _ in range(n)]; low = min(100, total // n); rest = total - low * n
        p = [low + int(rest * x / sum(w)) for x in w]; p[0] += total - sum(p); return p
    out = []; interest = {x['account']: int(x['interest_pf']) for x in read(BANK / f'closings/{y}-savings.csv')} if m == 12 else {}
    for x in read(BANK / f'months/{month}.csv'):
        k = x['account']; a = acc[k]
        if a['product'] != 'SP': continue
        nc, cr, nd, db = (int(x[f]) for f in ('credits', 'credit_pf', 'debits', 'debit_pf'))
        z = interest.get(k, 0)
        if z: nc -= 1; cr -= z
        if k not in before:                             # opened this month
            d = next((d for d in days if str(d) >= a['opened']), days[-1]); out.append((d, k, 'N', cr))
            assert (nc, nd) == (1, 0), k; continue
        end = r.choice(days[len(days) // 2:]) if k in gone else None; pool = [d for d in days if not end or d < end]
        moves = [(r.choice(pool), 'E', v) for v in split(cr, nc)]
        out_ = split(db, nd); last = out_.pop() if end and out_ else 0
        moves += [(r.choice(pool), 'A', v) for v in out_]; moves.sort(key=lambda t: (t[0], t[1] == 'A'))
        b, low = before[k], 0
        for _, t, v in moves: b += v if t == 'E' else -v; low = min(low, b)
        if low < 0:                                     # deposits first, on the same days
            ds = [t[0] for t in moves]; moves = [(d, *t[1:]) for d, t in zip(ds, sorted(moves, key=lambda t: t[1] == 'A'))]
        since, sum_ = None, 0
        for d, t, v in moves:
            if t == 'A':
                if since is None or (min(d.day, 30) - since) >= 30: since, sum_ = min(d.day, 30), 0
                if sum_ + v > 200000: t, sum_ = 'V', 200000
                else: sum_ += v
            out.append((d, k, t, v))
        if end: out.append((end, k, 'L', last + z))
        elif z: out.append((days[-1], k, 'Z', z))
    return sorted(out, key=lambda t: t[:2])
if __name__ == '__main__':
    month = sys.argv[1]; (BANK / 'daily').mkdir(exist_ok=True); rows = month_postings(month)
    with open(BANK / f'daily/{month}-savings.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['date', 'account', 'kind', 'amount_pf']); w.writerows(rows)
    print(len(rows), 'postings on', len({r[0] for r in rows}), 'days', {k: sum(r[2] == k for r in rows) for k in 'EAVNL'})
