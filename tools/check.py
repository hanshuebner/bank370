#!/usr/bin/env python3
"""Check the books and print the figures used in reports."""
import csv, collections, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
rd = lambda p: list(csv.DictReader(open(ROOT / p, encoding='utf-8')))
C = collections.Counter
acc, cust, staff = rd('sim/bank/accounts.csv'), rd('sim/bank/customers.csv'), rd('sim/people/staff.csv')
true = {x['customer']: x['true_identity'] for x in rd('sim/world/true_identity.csv')}
fm = lambda pf: f'{pf / 100:,.2f}'
assert len({a['account'] for a in acc}) == len(acc), 'duplicate account key'
ids = {c['customer'] for c in cust}
assert len(ids) == len(cust) and all(a['customer'] in ids for a in acc), 'customer reference broken'
prod = {a['account']: a['product'] for a in acc}

def sheet(bal):
    s = C()
    for k, v in bal.items():
        p = prod[k]
        if p in ('GP', 'GB'): s['current accounts' if v >= 0 else 'overdrafts'] += v
        else: s[{'SP': 'savings', 'TD': 'term deposits', 'PL': 'personal loans', 'BL': 'business loans', 'ML': 'mortgages'}[p]] += v
    return s
opening = {a['account']: int(a['balance_pf']) for a in acc}
s = sheet(opening)
want = {'current accounts': 110, 'savings': 234, 'term deposits': 130, 'personal loans': -44, 'mortgages': -95}
for k, v in want.items(): assert s[k] == v * 10**8, (k, s[k])
assert s['overdrafts'] + s['business loans'] == -246 * 10**8
print('opening balances agree with the balance sheet')
print('accounts', len(acc), dict(C(a['bank'] for a in acc)), dict(C(a['product'] for a in acc)))
print('customer records', len(cust), 'real customers', len(set(true.values())), 'at more than one bank', sum(n > 1 for n in C(true.values()).values()))
nums = C(a['number'] for a in acc)
print('account numbers used more than once', sum(n > 1 for n in nums.values()), 'accounts affected', sum(n for n in nums.values() if n > 1), 'worst', max(nums.values()))
print('records without birth date', sum(c['kind'] == 'P' and not c['born'] for c in cust))
g = collections.defaultdict(list)
for c in cust: g[c['name'], c['born'], c['street'], c['town']].append(c)
print('customers found twice by exact comparison', sum(len({x['bank'] for x in v}) > 1 for v in g.values()))
print('staff', len(staff), 'yearly cost DM', round(sum(int(x['monthly_salary_dm']) for x in staff) * 12 * 1.18), dict(C(x['department'] for x in staff)), dict(C(x['from_bank'] for x in staff)))
bal = opening
for f in sorted((ROOT / 'sim/bank/months').glob('*.csv')):
    n, new = C(), {}
    for x in csv.DictReader(open(f, encoding='utf-8')):
        k = x['account']; c = int(x['closing_pf'])
        assert bal[k] + int(x['credit_pf']) - int(x['debit_pf']) == c, k
        new[k] = c; n[prod[k]] += int(x['credits']) + int(x['debits'])
    assert new.keys() == bal.keys()
    bal = new
    print(f.stem, 'postings', dict(n)); [print('  ', k, fm(v)) for k, v in sheet(bal).items()]
print('books balance')
