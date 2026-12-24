#!/bin/bash
# The savings accounts at the end of the year, on the bank's machine: yearend.sh YYYY. After the last evening run of December (parallel.sh, with its
# month-end tape) and before month-end.sh. JAHRZINS credits the interest and opens the new year; then every account's interest is compared with
# interest_check.py, every balance with the books of the simulation, and the new state goes to a tape that is kept for ten years.
Y=$1; [ -f "sim/bank/closings/$Y-savings.csv" ] || cd "$(dirname "$0")/../.." || exit 1
[ -f "sim/bank/closings/$Y-savings.csv" ] || { echo "The books of December $Y are not closed."; exit 1; }
. <(sed -n '/^pw()/,/^OPEN=/p' system/savings/parallel.sh | sed '$d'); B=./system/bankctl; T=yearend; DRIVE=BAND1; DA=480; [ -z "$TOGETHER" ] || { DRIVE=BAND3; DA=482; }      # TOGETHER=1: OS/360 is up and has the first drive
 PUNCH=system/work/cards/STANZER1.punched; D=$(mktemp -d)
trap 'tmux kill-session -t =$T 2>/dev/null; : > $PUNCH; rm -rf $D' EXIT
settle(){ local a=-1; for i in $(seq 60); do sleep 2; [ "$(wc -l < $PUNCH)" -gt 50000 ] && [ "$a" = "$(wc -l < $PUNCH)" ] && return; a=$(wc -l < $PUNCH); done; echo "Punch did not finish."; exit 1; }
{ echo ':READ JAHRZINS EXEC A1'; cat system/savings/jahrzins.exec; } > $D/deck
on; deck $D/deck; cms 'readcard *' "jahrzins ${Y:2}" | grep -v 'RUNNING\|SYSPROG\|^File ' | tee $D/run; grep -q 'JAHRESABSCHLUSS FERTIG\|IST SCHON ABGESCHLOSSEN' $D/run || exit 1
: > $PUNCH; cms 'cp spool 00d off class p' 'punch zinslist daten c (noheader' 'cp close 00d' > /dev/null || exit 1; settle; cp $PUNCH $D/list
: > $PUNCH; cms 'punch sparalt daten a (noheader' 'cp close 00d' > /dev/null || exit 1; settle; cp $PUNCH $D/new
scratch(){ awk -F, '$3=="scratch"{print $1; exit}' sim/tapes/catalogue.csv; }; [ -n "$(scratch)" ] || $B tape new 1; V=$(scratch); [ -n "$V" ] || { echo "No tape."; exit 1; }
$B tape mount $DRIVE $V ring && $B console "/attach $DA to sparen as 181" > /dev/null; sleep 1.5
cms 'tape rew' 'tape dump * * a' 'tape wtm 2' 'tape rew' 'tape load sparalt daten c' 'compare sparalt daten a sparalt daten c' 'tape rew' 'cp detach 181' > $D/tape || exit 1
grep -q COMPARING $D/tape && ! grep -qi 'DMS[A-Z]*[0-9]*[ES]\|do not compare\|not found' $D/tape || { cat $D/tape; exit 1; }
off; $B tape unmount $DRIVE; $B tape note $V "Savings accounts after the interest of $Y" "$((Y + 10))-12-31" 'Bahnhofstraße vault'; echo "Tape $V, kept until the end of $((Y + 10))"
python3 system/savings/interest_check.py $Y-12 $D/list; a=$?
python3 - $Y $D/new <<'PY'; b=$?
import sys
sys.path.insert(0, 'tools')
from books import *
num = {x['account']: x['new_number'] for x in read(BANK / 'new-numbers.csv')}; acc = accounts(); got = {}
want = {num[x['account']]: int(x['closing_pf']) for x in read(BANK / f'months/{sys.argv[1]}-12.csv') if acc[x['account']]['product'] == 'SP'}
for l in open(sys.argv[2], encoding='latin-1'):
    l = l.rstrip('\r\n').lstrip('\f')
    if l[:8].isdigit() and len(l) >= 27: s = l[16:27]; c = '{ABCDEFGHI'.find(s[-1]); got[l[:8]] = int(s if c < 0 else s[:-1] + str(c))
gone = [k for k in want if k not in got and want[k] == 0]; bad = [k for k in want if got.get(k, 0) != want[k]] + [k for k in got if k not in want]
print(f'Every balance compared: {len(got)} accounts, {sum(got.values()) / 100:.2f} DM on the machine, {sum(want.values()) / 100:.2f} in the books, {len(bad)} different', bad[:5]); sys.exit(bool(bad))
PY
exit $((a + b))
