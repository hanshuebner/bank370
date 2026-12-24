#!/usr/bin/env python3
"""Simple cost accounting, once a year (decision 59). Usage: costs.py YYYY [transfer rate, default .05]
What a posting, an account and a branch cost, against charges and interest margin. It only reads the books.
Quantities (accounts, postings, balances, charges) and the totals of cost and income come from the books. HOW THE COSTS ARE SPREAD AND THE RATES BELOW ARE ASSUMPTIONS.
Not here: loan losses and tax; no branch is charged with them."""
import collections, csv, sys
from books import *
Y = sys.argv[1]; TRANSFER = float(sys.argv[2]) if len(sys.argv) > 2 else .05      # what money is worth inside the bank: a deposit earns it, a loan pays it (assumed)
RATE = {'SP': .045, 'TD': .0425, 'CR': .005, 'GO': .10, 'BL': .085, 'PL': .095, 'ML': .075}      # yearly; savings and current accounts as decided, the rest assumed
OTHER = {'rooms': .40, 'post and forms': .30, 'machine': .10, 'general': .20}      # the 5 million DM of other operating cost
COUNTER, LENDING_NEW = .60, .50      # share of the counter staff's time for postings (rest: advice, accounts); share of Lending's time for new loans
CENTRAL = {'Management', 'Accounting', 'Personnel and Buildings', 'Internal Audit'}
acc = accounts(); names = {'GP': 'Current, private', 'GB': 'Current, business', 'SP': 'Savings', 'TD': 'Term deposits', 'PL': 'Personal loans', 'BL': 'Business loans', 'ML': 'Mortgages'}
posts, bal, months_open, fees, debit = (collections.Counter() for _ in range(5)); over = collections.Counter()
for m in range(1, 13):
    for x in read(BANK / f'months/{Y}-{m:02d}.csv'):
        k = x['account']; a = acc[k]; key = a['product'], a['office']; v = int(x['closing_pf']); posts[key] += int(x['credits']) + int(x['debits']); months_open[key] += 1 / 12
        if a['product'] in ('GP', 'GB') and v < 0: over[key] -= v / 12
        else: bal[key] += abs(v) / 12
for q in range(1, 5):
    for x in read(BANK / f'closings/{Y}-Q{q}.csv'):
        a = acc[x['account']]; key = a['product'], a['office']; fees[key] += int(x['fees_pf']); debit[key] += int(x['interest_charged_pf'])
new = collections.Counter((a['product'], a['office']) for a in acc.values() if a['opened'][:4] == Y)
# the books
res = [r for r in read(ROOT / 'sim/finance/result.csv') if r['month'][:4] == Y]; assert len(res) == 12; tot = lambda c: sum(int(r[c]) for r in res)
off = -sum(int(e['amount_pf']) for e in read(ROOT / 'sim/finance/entries.csv') if e['month'][:4] == Y and e['item'] == 'Result' and e['note'].startswith('Written off'))
staff_total, other, project, income = tot('staff_pf'), tot('other_pf'), tot('project_pf'), tot('income_pf')
# staff by place of work, everybody there at the end of the year
dep = {}; 
for s in read(ROOT / 'sim/people/staff.csv'): dep[s['no']] = [s['department'], s['office'], int(s['monthly_salary_dm'])]
for c in read(ROOT / 'sim/people/changes.csv'):
    if c['date'] > f'{Y}-12-31': continue
    if c['change'] == 'joins': dep[c['no']] = ['EDV', 'E1', int(c['detail'].split(' DM a month')[0].split()[-1])]
    if c['change'] == 'leaves': dep.pop(c['no'], None)
for s in read(ROOT / 'sim/people/assignments.csv'):
    if s['no'] in dep and s['department'] == 'EDV' and s['from'] <= f'{Y}-12-31': dep[s['no']][0] = 'EDV'
pay = collections.Counter(); heads = collections.Counter()
for d, o, v in dep.values():
    place = o if d == 'Retail' else d; pay[place] += v; heads[place] += 1
f = staff_total / sum(pay.values()); pay = {k: v * f for k, v in pay.items()}; H = sum(heads.values()); rooms = {k: other * OTHER['rooms'] * n / H for k, n in heads.items()}
full = {k: pay[k] + rooms[k] for k in pay}; offices = sorted(k for k in full if len(k) == 2)
machine = full['EDV'] + project + off + other * OTHER['machine']; P = sum(posts.values())
branch_all = sum(full[o] for o in offices); active = {k: v for k, v in months_open.items()}; A = sum(active.values())
unit = {'counter': branch_all * COUNTER / P, 'bookkeeping': full['Operations'] / P, 'machine': machine / P, 'post and forms': other * OTHER['post and forms'] / P}
loans = {k: v for k, v in active.items() if k[0] in ('PL', 'BL', 'ML')}; NL = sum(new[k] for k in loans); newloan = full['Lending'] * LENDING_NEW / NL; oldloan = full['Lending'] * (1 - LENDING_NEW) / sum(loans.values())
advice = branch_all * (1 - COUNTER) / A; central = sum(full[k] for k in CENTRAL) + other * OTHER['general']; each = sum(unit.values())
direct = {k: posts[k] * each + active[k] * advice + (new[k] * newloan + active[k] * oldloan if k in loans else 0) for k in active}; add = central / sum(direct.values())
cost = {k: v * (1 + add) for k, v in direct.items()}
margin = {}
for k in active:
    p = k[0]; margin[k] = bal[k] * (TRANSFER - RATE['CR'] if p in ('GP', 'GB') else TRANSFER - RATE[p] if p in ('SP', 'TD') else RATE[p] - TRANSFER) + (debit[k] - over[k] * TRANSFER if p in ('GP', 'GB') else 0)
M = lambda v: f'{v / 1e8:8.2f}'; DMs = lambda v: f'{v / 100:9.2f}'
total = staff_total + other + project + off; assert abs(sum(cost.values()) - total) < 100, (sum(cost.values()), total)
print(f'{Y}: cost {M(total)} million DM (staff {M(staff_total)}, other {M(other)}, project {M(project)}, written off {M(off)}); people {H}; money inside the bank at {TRANSFER:.2%}')
print(f'\none posting ({P:,} in the year), DM, without central cost:', *(f'{k} {v / 100:.3f};' for k, v in unit.items()), f'together {each / 100:.3f}; with central cost (+{add:.0%}) {each * (1 + add) / 100:.3f}')
print(f'one account a year, advice and care: {advice * (1 + add) / 100:.2f} DM; a new loan {newloan * (1 + add) / 100:.2f}, a running loan {oldloan * (1 + add) / 100:.2f} DM a year\n')
def table(title, i, label):
    print(f'{title:22}{"accounts":>9}{"postings":>10}{"cost":>8}{"charges":>8}{"margin":>8}{"left":>8}   DM an account: cost, left')
    for g in sorted({k[i] for k in active}, key=label.index):
        s = lambda d: sum(v for k, v in d.items() if k[i] == g); c, e, m, n = s(cost), s(fees), s(margin), s(active)
        print(f'{(names.get(g) or title_of[g]):22}{n:9.0f}{s(posts):10}{M(c)}{M(e)}{M(m)}{M(e + m - c)}{DMs(c / n)}{DMs((e + m - c) / n)}')
title_of = {x['office']: f"{x['office']} {x['name']}" for x in read(BANK / 'offices.csv')}
table('Kind of account', 0, list(names)); print(); table('Branch', 1, offices)
c, e, m = sum(cost.values()), sum(fees.values()), sum(margin.values()); print(f'{"All":22}{A:9.0f}{P:10}{M(c)}{M(e)}{M(m)}{M(e + m - c)}')
print(f'\nincome in the books {M(income)}; not explained by accounts (securities, Bundesbank reserve, other banks): {M(income - e - m)} million DM')
own = {o: full[o] for o in offices}; print('\nstaff and rooms of the branch alone, million DM:', *(f'{o} {v / 1e8:.2f}' for o, v in own.items()))
