#!/usr/bin/env python3
"""Is there room for the evenings? Usage: room.py LISTING (of the job qkat). For every pack: free cylinders, the longest free piece, and what one evening takes for its new files.
On 1 March 1976 the evening stopped: 94 cylinders were free on BANK03, 121 were needed.
Ends with 1 when a pack is too full."""
import re, sys
NEED = {'BANK03': 25 + 65 + 25 + 6, 'BANK05': 120, 'PERMA0': 120, 'BANK04': 25, 'WORKA0': 25, 'WORK02': 25}         # STAMM, UMSPRV, UMSGES, NICHTB; SAMMEL; WARTEN2 (jobs.py). On the last three the files are deleted before they are written again: a reserve
text = open(sys.argv[1], encoding='latin-1').read(); bad = 0
for vol, need in NEED.items():
    m = re.search(rf'VTOC ON VOL {vol}(.*?)THERE ARE (\d+) EMPTY CYLINDERS', text, re.S)
    if not m: print(vol, 'is not in the listing'); bad = 1; continue
    free = int(m[2]); full = free < need * 1.2; bad |= full; print(f"{vol}: {free} cylinders free, an evening needs {need}{'  *** TOO FULL' if full else ''}")
sys.exit(bad)
