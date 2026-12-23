#!/usr/bin/env python3
"""compare.py LISTING YYYY-MM: every ledger account of the machine's balance sheet (listing of job hbuch) against the paper books."""
import re, sys, vouchers
want = {k: v for k, v in vouchers.ledger(sys.argv[2]).items() if k in vouchers.CHART}; got = {}
for l in open(sys.argv[1], encoding='latin-1'):
    m = re.match(r' (\d{3}) .{30} +(?:[\d.,]+-? +){3}([\d.]+,\d\d)(-?) *$', l.rstrip('\n'))
    if m: got[m[1]] = int(re.sub(r'\D', '', m[2])) * (-1 if m[3] else 1)
bad = {k: (want.get(k), got.get(k)) for k in vouchers.CHART if want.get(k, 0) != got.get(k)}
print(len(got), 'ledger accounts compared,', len(bad), 'different', bad or ''); sys.exit(bool(bad))
