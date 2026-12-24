#!/bin/bash
# week.sh YYYY-MM PREV [FIRST]: the days of the month that are really played at the bank's counters (LIVE in tools/movements.py): every morning the accounts, the business of the day at the terminals,
# the second calculation, the evening for current accounts and savings, every account compared. Before month.sh, which goes on with the evenings after them (WEEK=, DAY=). PREV: the month before, YYMM.
# Work files in $S as for month.sh; the guest is started here and stays up. PLACES: counters first, the last one is Lending's; if nothing is given, both counters of every branch that posts at the screen by then. FIRST=n: go on with the n-th day; EVENING=1: that day is closed and its journal taken over, only its evening is missing. GOON=1: the counters have the names of the savers and the blocks of the evening before already.
# RESUME=1: the counters are open, only the customers stopped coming: go on with the business of that day where it was. RESUME=open: the morning's accounts are made, but the counters did not open.
# ONE=1: only this one day (system/run-month.sh). If the machine is switched off in the middle of the day (backup at 04:15 while the clock is paused), OS/360 is started again and the counters go on where they were.
cd "$(dirname "$0")/../.." || exit 1; export S=${S:?}; M=$1; n=${M:2:2}${M:5:2}; PV=$2; G=system/mvt/guest; B=./system/bankctl; K=system/kasse; export PLACES=${PLACES:-$(python3 -c "import sys; sys.path.insert(0,'tools'); from movements import COUNTERS, LIVE; d = min(x for x in LIVE if x[:7] == '$M'); print(*(f'{b}K{i}' for b, x in COUNTERS.items() if x <= d for i in (1, 2)), 'KREDIT1', sep=',')")}; N=$(tr , '\n' <<< "$PLACES" | wc -l)
W=$S/g$n; P=$S/p$n; t() { echo "$(date +%T) $*"; }; stop_() { t "$*"; echo week-done WRONG; exit 1; }; short() { echo "${1:2:2}${1:5:2}${1:8:2}"; }
job() { python3 $K/jobs.py "$@" > $S/$1.jcl; NOLIST=1 KEEP=1 MAX=120 bash $G/sub.sh $1 > $S/$1.out; bash $G/lst.sh $S/$1.txt > /dev/null; ! grep -aq "IEF272I\|IEF452I" $S/$1.txt && grep -q "STEP: .*RC=0000" $S/$1.out && ! grep "STEP: " $S/$1.out | grep -vq 'RC=000[04]'; }
i=${3:-1}; export LIVE_DAYS=$(python3 -c "import sys,json; sys.path.insert(0,'tools'); import movements; print(json.dumps(sorted(d for d in movements.LIVE if d[:7]=='$M')))")
names=names; new=1; [ -z "$GOON" ] || names= new=; $B console '/query names' | grep -q 'MVS ' || { t guest; bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh > $S/up2.out 2>&1; }
# the machine was switched off (every night at 04:15 for the backup) while the counters were open or waited for the director's clock: OS/360 once more
again(){ t 'the machine was switched off, the counters open again'; for x in $(seq 120); do $B console '/query time' 2>/dev/null | grep -q 'TIME IS' && break; sleep 5; done; bash $G/mvsdown.sh > $S/down.out 2>&1; bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh cold > $S/up2.out 2>&1; bash $K/test.sh lines $N > $S/lines.log; }
[ "$RESUME" = 1 ] || { t lines; bash $K/test.sh lines $N | tee $S/lines.log; grep -q 'not connected' $S/lines.log && stop_ 'lines'; }
while [ -f $W/w$i/kasse ]; do read -r _ _ day last _ < <(grep ^evening $W/w$i/plan); D=$S/day-$day; mkdir -p $D; t "$day, the evening before was $last"
  if [ -z "$EVENING" ]; then
  if [ -z "$RESUME" ]; then
  prev=$(ls $S/g$PV/w*/sperre* $([ $i = 1 ] || ls $W/w$((i - 1))/sperre*) | sort -V | tail -1); [ -n "$new" ] && { new=; job kblock $prev || stop_ 'blocks of the last evening'; }      # from here on the counters keep them
  bash $K/day.sh morning $(short $last) $(short $day) SPAREN $names > $D/morning.out 2>&1 || { cat $D/morning.out; stop_ 'no accounts for the counters'; }; names=
  bash $K/day.sh accounts $D > $D/opening.out || stop_ 'opening'; cat $D/opening.out
  python3 - $D/opening.out $W/w$i/plan $P/plan.csv $day $S/p$PV/plan.csv <<'PY' || stop_ 'the accounts of the morning are not those of the books'
import re, sys
x = open(sys.argv[1]).read().split(); giro = int(re.search(r'old ([\d.,-]+)', open(sys.argv[2]).read())[1].replace('.', '').replace(',', '')); rows = [l.split(',') for l in open(sys.argv[3])][1:]
before = [r for r in rows if r[0] < sys.argv[4]] or [l.split(',') for l in open(sys.argv[5])][1:]; sav = int(before[-1][4]); print('current accounts', giro, 'savings', sav, 'in the books'); sys.exit(int(x[4]) != giro or int(x[2]) != giro + sav)
PY
  (. $G/tk.sh; k mvs "set clock=$($B clock | sed 's/.* \([0-9][0-9]\):\([0-9][0-9]\)$/\1.\2.00/')" 1 6) > $D/clock.out      # the clock of OS/360 runs ahead when the bank's clock was fast or stood still (1 August 1977)
  # OS/360 needs its time to open the terminals, about a second and a half for each: while the director has paused the clock, the counters wait here.
  # The program opens only when every terminal is on: on 1 September 1977 it met the 13th in the very moment it was switched on, and its answer was lost
  python3 $K/desk.py cards $D > /dev/null; rm -f $D/told.jsonl; fi; while :; do rm -f $D/seated; [ "$RESUME" = 1 ] || { was=$(pgrep -xo hercules); $B gate; [ "$was" = "$(pgrep -xo hercules)" ] || again; }; [ "$RESUME" = 1 ] || (for x in $(seq 300); do [ -e $D/seated ] && break; sleep .2; done; LIVE=live timeout 180 bash $K/test.sh open $D $N $(short $day) > $D/open.out 2>&1 || { tail -3 $D/open.out; pkill -f "desk.py play $D"; }) & python3 $K/desk.py play $D $day $W/w$i/kasse $P/$day.kasse | cut -c1-600; r=${PIPESTATUS[0]}; wait; RESUME=; [ $r = 3 ] || break
    again; done
  python3 $K/desk.py stop $D; sleep 4; bash $G/lst.sh $S/kasse.txt > /dev/null; grep -a "^KASSE GESCHL\|ABEND" $S/kasse.txt; bash $K/test.sh list $D | tail -3; [ $r = 0 ] || stop_ 'the counters did not do what the books say'; tail -1 <(python3 $K/load.py check $D $D/list) | grep -q '^0 diff' || stop_ 'second calculation'
  bash $K/day.sh evening $(short $day) 1 SPAREN > $D/evening.out || { cat $D/evening.out; stop_ 'the journal was not taken over'; }
  fi; EVENING= names= new=
  ONLY=1 TAPES=1 bash system/giro/parallel.sh $W $i > $D/giro.out 2>&1 || { tail -5 $D/giro.out; stop_ 'current accounts'; }; grep "expected\|ANDERS\|tape" $D/giro.out | cut -c1-160; grep -q 'ANDERS 0000000' $D/giro.out || stop_ 'current accounts'
  TOGETHER=1 WEEKLY=1 bash system/savings/parallel.sh $M $P $day $day > $D/savings.out 2>&1 || { tail -5 $D/savings.out; stop_ 'savings'; }; tail -1 $D/savings.out | cut -c1-160
  [ -z "$SIDE" ] || { JOURNAL=KASSE.SPARK1 bash system/savings/mvs.sh week $P $day > $D/side.out 2>&1 || { cat $D/side.out; stop_ 'savings under OS/360'; }; tail -1 $D/side.out; }      # SIDE=1: side by side (decision 89)
  job kkont 'KASSE.SPERRE(0)' && python3 $K/desk.py blocks $D $W/w$i/sperre1 $S/kkont.txt || stop_ 'blocks'; rm -f $D/karten; i=$((i + 1)); [ -z "$ONE" ] || break; done
t lines back; bash $K/test.sh away $N | tail -3; echo "week-done WEEK=$i"
