#!/usr/bin/env python3
"""Check the books and print the figures used in reports."""
import collections
from books import *
rd = lambda p: read(ROOT / p)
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
every, everyone, gone = accounts(), customers(), {c['account']: c['month'] for c in rd('sim/bank/closures.csv')}
assert len(every) == len(acc) + len(rd('sim/bank/new-accounts.csv')) and all(a['customer'] in everyone for a in every.values())
prod = {k: a['product'] for k, a in every.items()}
bal = opening
for f in months():
    m, n, new = f.stem, C(), {}
    desk = C()
    for t in read(BANK / f'counter/{m}.csv'): desk[t['account'], 'c'] += int(t['credit_pf']); desk[t['account'], 'd'] += int(t['debit_pf'])
    for x in read(f):
        k = x['account']; c = int(x['closing_pf'])
        assert bal.get(k, 0) + int(x['credit_pf']) - int(x['debit_pf']) == c, k
        assert k in bal or every[k]['opened'][:7] == m, f'{k} appeared from nowhere'
        assert int(x['credit_pf']) >= desk[k, 'c'] and int(x['debit_pf']) >= desk[k, 'd'], f'{k} counter entries missing'
        assert prod[k] in ('GP', 'GB') or (c <= 0 if prod[k] in ('PL', 'BL', 'ML') else c >= 0), f'{k} has the wrong sign'
        assert gone.get(k) != m or c == 0, f'{k} closed with a balance'
        new[k] = c; n[prod[k]] += int(x['credits']) + int(x['debits'])
    assert not bal.keys() - new.keys(), 'accounts vanished'
    print(m, 'accounts', len(new), 'postings', dict(n)); [print('  ', k, fm(v)) for k, v in sheet(new).items()]
    bal = {k: v for k, v in new.items() if gone.get(k) != m}
wait = counter_txns(last_closed_month())
now = balances()
assert all(prod[t['account']] not in ('SP',) or now[t['account']] >= 0 for t in wait)
print('counter vouchers since then', len({t['voucher'] for t in wait}))
import renumber
given = rd('sim/bank/new-numbers.csv')
assert all(renumber.valid(x['new_number']) for x in given), 'new number with a wrong check digit'
assert len({x['new_number'] for x in given}) == len(given) == len({x['account'] for x in given}), 'new number given twice'
assert all(every[x['account']]['number'] == x['old_number'] for x in given), 'old number wrong'
missing = every.keys() - gone.keys() - {x['account'] for x in given}
assert not missing, f'{len(missing)} open accounts without a new number: run renumber.py'
print('new account numbers', len(given), 'all valid and unique')
print('books balance')
