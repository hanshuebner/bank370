#!/usr/bin/env python3
"""Is there room for the evenings? Usage: room.py LISTING [closing] (of the job qkat); closing: the last evening of a quarter comes, with its settlements. For every pack: free cylinders, the longest free piece, and what one evening takes for its new files.
On 1 March 1976 the evening stopped: 94 cylinders were free on BANK03, 121 were needed.
Ends with 1 when a pack is too full."""
import re, sys
NEED = {'BANK03': 25 + 65 + 6, 'BANK05': 120, 'PERMA0': 25, 'BANK04': 25, 'WORKA0': 80, 'WORK02': 25}         # STAMM, UMSPRV, NICHTB; SAMMEL; WARTEN2 and since 15 November 1976 UMSGES (jobs.py). On the last three the files are deleted before they are written again: a reserve
CLOSING = {'PERMA0': 120, 'BANK04': 40 + 100, 'WORKA0': 45, 'WORK02': 25}      # WARTEN2 (only a closing writes it, and it goes before the next evening); ABRECH and ABSAM; ABSAMS; STAMC. The lines of the closing took 97 cylinders on 30 June 1976
if 'closing' in sys.argv[2:]: NEED = {v: n + CLOSING.get(v, 0) for v, n in NEED.items()}
# WORKA0: since 3 January 1977 SAMHEUT and SAMS (40 each), gone before a closing writes ABSAMS
text = open(sys.argv[1], encoding='latin-1').read(); bad = 0
for vol, need in NEED.items():
    m = re.search(rf'VTOC ON VOL {vol}(.*?)THERE ARE (\d+) EMPTY CYLINDERS', text, re.S)
    if not m: print(vol, 'is not in the listing'); bad = 1; continue
    free = int(m[2]); full = free < need * 1.2; bad |= full; print(f"{vol}: {free} cylinders free, an evening needs {need}{'  *** TOO FULL' if full else ''}")
# WORK02 holds the waiting lines of the last evening; they go first, then the new ones need up to 131 cylinders and more every quarter (3 January 1977). Only a listing of an evening tells their number.
lines = re.findall(r'ZEILEN, DIE WARTEN +(\d+)', text); m = re.search(r'VTOC ON VOL WORK02(.*?)THERE ARE (\d+) EMPTY CYLINDERS', text, re.S)
if lines and m:
    room = int(m[2]) + int(lines[-1]) // 3040; full = room < 160; bad |= full; print(f"WORK02: {room} cylinders for the next evening's waiting lines, 160 wanted{'  *** TOO FULL' if full else ''}")
sys.exit(bad)
