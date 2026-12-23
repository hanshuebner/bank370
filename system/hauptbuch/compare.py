#!/usr/bin/env python3
"""The machine's balance sheets (listing of job hbuch or hwoche) against the paper books.
compare.py LISTING YYYY-MM          every ledger account of the last page
compare.py LISTING YYYY-MM PLAN     also every evening of PLAN (vouchers.py evenings): current accounts, savings, clearing account zero, both sides equal"""
import re, sys, vouchers
pages = {}; day = None
for l in open(sys.argv[1], encoding='latin-1'):
    l = l.rstrip('\n'); m = re.search(r'HAUPTBUCH   ABEND VOM +(\d{6})', l)
    if m: day = m[1]; pages[day] = {}
    m = re.match(r' (\d{3}) .{30} +(?:[\d.,]+-? +){3}([\d.]+,\d\d)(-?) *$', l)
    if m and day: pages[day][m[1]] = int(re.sub(r'\D', '', m[2])) * (-1 if m[3] else 1)
wrong = []
if sys.argv[3:]:
    for l in open(sys.argv[3]):
        d, _, giro, sav = l.split(); p = pages.get(d, {})
        if not p or p['100'] + p['310'] != -int(giro) or p['200'] != -int(sav) or p['900'] or sum(p.values()): wrong.append(d)
    print(sum(1 for _ in open(sys.argv[3])), 'evenings compared,', len(wrong), 'different', *wrong)
got = pages[max(pages)] if pages else {}; want = vouchers.ledger(sys.argv[2]); bad = {k: (want.get(k, 0), got.get(k)) for k in vouchers.CHART if want.get(k, 0) != got.get(k)}
print(len(got), 'ledger accounts of', max(pages, default='-'), 'compared,', len(bad), 'different', bad or ''); sys.exit(bool(bad or wrong))
