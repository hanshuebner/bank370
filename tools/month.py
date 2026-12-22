#!/usr/bin/env python3
"""Run one paper month: monthly totals for every account and drawn events.

Usage: month.py YYYY-MM working_days
"""
import csv, json, math, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DM = 100
EVENTS = [('posting_machine_failure', .30), ('operations_resignation', .25), ('influenza', .40), ('month_end_difference', .35),
          ('customer_complaint_to_board', .30), ('article_in_local_paper', .15), ('business_customer_leaves', .10),
          ('double_credit_across_former_banks', .10), ('robbery', .01)]

def poisson(r, m):
    if m > 30: return max(0, round(r.gauss(m, math.sqrt(m))))
    l, k, p = math.exp(-m), 0, r.random()
    while p > l: k += 1; p *= r.random()
    return k

def movement(r, a, days):
    """Return credits count, credits, debits count, debits for one account."""
    p, bal, lim, orig = a['product'], a['balance'], a['limit'], a['original']
    if p in ('GP', 'GB'):
        if p == 'GP': n, turn = poisson(r, 8 * days / 22), r.lognormvariate(math.log(1000), .4) * DM
        else:
            size = r.lognormvariate(-.3, .77); n, turn = poisson(r, 60 * size * days / 22), 38000 * size * DM
        nc = min(n, max(1, round(n * (.2 if p == 'GP' else .4)))); nd = n - nc
        cr = round(turn) if nc else 0
        db = round(turn * r.uniform(.85, 1.15)) if nd else 0
        db = max(0, min(db, bal + cr + lim))
        return nc, cr, (nd if db else 0), db
    if p == 'SP':
        n = poisson(r, .85 * days / 22); nc = sum(r.random() < .6 for _ in range(n)); nd = n - nc
        cr = sum(round(r.lognormvariate(math.log(150), .7) * DM) for _ in range(nc))
        db = min(bal + cr, sum(round(r.lognormvariate(math.log(210), .7) * DM) for _ in range(nd)))
        return nc, cr, (nd if db else 0), db
    if p == 'TD': return 0, 0, 0, 0
    part = {'PL': 1 / 36, 'BL': 1 / 90, 'ML': 1 / 400}[p]
    cr = min(-bal, round(orig * part / 100) * 100)
    return (1 if cr else 0), cr, 0, 0

def main():
    month, days = sys.argv[1], int(sys.argv[2])
    clock = json.loads((ROOT / 'sim/clock.json').read_text())
    r = random.Random(f"{clock['seed']}/{month}")
    prior = sorted(x for x in (ROOT / 'sim/bank/months').glob('*.csv') if x.stem < month)
    closing = {x['account']: int(x['closing_pf']) for x in csv.DictReader(open(prior[-1], encoding='utf-8'))} if prior else {}
    out = open(ROOT / f'sim/bank/months/{month}.csv', 'w', newline='', encoding='utf-8')
    w = csv.writer(out, lineterminator='\n'); w.writerow(['account', 'credits', 'credit_pf', 'debits', 'debit_pf', 'closing_pf'])
    for a in csv.DictReader(open(ROOT / 'sim/bank/accounts.csv', encoding='utf-8')):
        a['balance'] = closing.get(a['account'], int(a['balance_pf']))
        a['limit'], a['original'] = int(a['limit_pf']), int(a['original_pf'])
        nc, cr, nd, db = movement(r, a, days)
        w.writerow([a['account'], nc, cr, nd, db, a['balance'] + cr - db])
    out.close()
    er = random.Random(f"{clock['seed']}/{month}/events")
    drawn = [n for n, p in EVENTS if er.random() < p]
    result = {'month': month, 'working_days': days, 'events': []}
    for n in drawn:
        e = {'event': n, 'day': er.randint(1, 28), 'severity': er.randint(1, 6), 'bank': er.choice('EGR')}
        if n == 'operations_resignation':
            e['staff_no'] = er.choice([s['no'] for s in csv.DictReader(open(ROOT / 'sim/people/staff.csv', encoding='utf-8')) if s['role'] == 'Bookkeeper'])
        result['events'].append(e)
    (ROOT / f'sim/journal/{month}-events.json').write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result, indent=1))

if __name__ == '__main__':
    main()
