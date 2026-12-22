#!/usr/bin/env python3
"""Show the date, or move it forward within the open month: clock.py [next | YYYY-MM-DD]"""
import datetime as dt, sys
from books import *
now = dt.date.fromisoformat(clock()['date'])
if len(sys.argv) > 1:
    new = next_business_day(now) if sys.argv[1] == 'next' else dt.date.fromisoformat(sys.argv[1])
    if new < now: sys.exit('time only moves forward')
    if not business_day(new): sys.exit(f'{new} is not a business day')
    if (new.year, new.month) != (now.year, now.month): sys.exit(f'close {str(now)[:7]} with month.py first')
    set_date(new); now = new
print(now, now.strftime('%A'))
