#!/bin/bash
# run-month.sh YYYY-MM PREV: a month whose books are closed, on the machine, along the bank's clock. PREV: the month before, YYMM. Work files in $S (evenings.py and parallel.py have run). SIDE=1: savings a second time under OS/360.
# The clock may be stopped, slowed down or given a time to stop at whenever the director likes (system page, bankctl clock). The bank then stands exactly there: every evening before that day is posted, and at the counters
# everything is done that was due by that minute. Such a day is played at the terminals; so are all days as long as the clock runs at most 20 times as fast because the director wants it so. The other days fly past
# and their evenings are posted together. RESUME=1: see week.sh. FIRST=n: go on with the n-th tape of the month. Ends with "run-month-done" or "run-month-done WRONG".
cd "$(dirname "$0")/.." || exit 1; export S=${S:?}; M=$1; n=${M:2:2}${M:5:2}; PV=$2; W=$S/g$n; P=$S/p$n; G=system/mvt/guest; B=./system/bankctl; i=${FIRST:-1}; t() { echo "$(date +%T) $*"; }; bad() { t "run-month-done WRONG $*"; exit 1; }
date_() { python3 -c "import sys; sys.path.insert(0,'tools'); import books; books.set_date('$1')"; }; plan() { python3 system/kasse/replan.py $M $W $P "$@" || exit 1; }
want() { python3 -c "import json; c=json.load(open('system/work/clock-control.json')); print('pause' if c['director'] and not c['speed'] else 'slow' if c['director'] and c['speed'] <= 20 else 'fast', (c['stop'] or '-')[:10])" 2>/dev/null || echo fast -; }
now() { $B clock | sed 's/.*on the machine //'; }; guest() { [ "$1" = down ] || { bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh > $S/up2.out 2>&1; return; }; ! $B console '/query names' | grep -q 'MVS ' || bash $G/mvsdown.sh 2>/dev/null | tail -1; }
evenings() { # LAST-WEEK: the evenings of the tapes i to LAST-WEEK, all of them already past
  local z=$1 a b sp x; [ $z -ge $i ] || return 0; a=$(plan list $i | head -1 | cut -d' ' -f2); b=$(plan list $i | awk -v z=$z '$1==z{print $3}'); t "evenings $a to $b"; guest up
  python3 system/giro/jobs.py qkat > $S/qkat.jcl; NOLIST=1 KEEP=1 MAX=60 bash $G/sub.sh qkat > $S/qkat.out; bash $G/lst.sh $S/qkat.txt > /dev/null; python3 system/giro/room.py $S/qkat.txt || bad room
  (TOGETHER=1 WEEKLY=1 bash system/savings/parallel.sh $M $P $a $b > $P.a 2>&1; echo "rc $?" >> $P.a) & sp=$!; : > $W.a
  for x in $(seq $i $z); do ONLY=1 TAPES=1 bash system/giro/parallel.sh $W $x >> $W.a 2>&1 || { wait $sp; tail -4 $W.a; bad current accounts; }; done; wait $sp; tail -2 $P.a; cut -c1-160 $W.a | grep 'expected\|WRONG'; grep -q '^rc 0' $P.a || bad savings
  [ -z "$SIDE" ] || bash system/savings/side.sh $M $P $a $b | tee $S/side.log; [ -z "$SIDE" ] || tail -1 $S/side.log | grep -q 'side-done$' || bad side; i=$((z + 1)); }
while :; do
  [ -n "$RESUME" ] || $B gate; rest=$(plan list $i); [ -n "$rest" ] || break; last=$(tail -1 <<< "$rest" | cut -d' ' -f3); read -r how stop < <(want)
  in_() { awk -v d=$1 '$2<=d && d<=$3{print $1}' <<< "$rest"; }                       # the tape of a day that is still to come; a day off has none
  isday() { grep -q "^$1," $P/plan.csv; }
  if isday "$stop" && [ -n "$(in_ $stop)" ]; then plan play $stop $i; fi               # known beforehand: played from the morning on, at the time of the clock
  [ $how != slow ] || plan play $(head -1 <<< "$rest" | cut -d' ' -f2) $i
  rest=$(plan list $i); read -r w day _ < <(awk '$4==1' <<< "$rest" | head -1); goal=${day:-$last}; hour=$([ -n "$day" ] && echo 07:45 || echo 18:00)
  if [ -n "$day" ] && [[ "$(now)" > "$day 07:44" ]]; then :                            # that morning has come already
  else guest down; until ! $B status | grep -q "in use"; do sleep 5; done; $B staff come > /dev/null; date_ $goal; t "the clock runs to $goal $hour"; STOPS=1 STAFF=stay $B advance $hour > $S/advance.out 2>&1; r=$?; head -3 $S/advance.out; $B staff home > /dev/null; [ $r = 0 ] || [ $r = 3 ] || bad clock
    if [ $r = 3 ]; then at=$(now); d=${at:0:10}; read -r how _ < <(want); [ $how != fast ] || continue      # another time to stop: a new plan
      rest=$(plan list $i); if isday $d && [ -n "$(in_ $d)" ]; then plan play $d $i; rest=$(plan list $i); w=$(in_ $d); day=$d        # stopped in the middle of a day: what was due by now is done while the clock stands
      else evenings $(awk -v d=$d '$3<d{z=$1} END{print z+0}' <<< "$rest"); guest down; t "everything is posted up to $at"; continue; fi; fi; fi
  if [ -n "$day" ]; then $B staff home > /dev/null; date_ $day; evenings $((w - 1)); t "$day at the counters"; ONE=1 bash system/kasse/week.sh $M $PV $w | tee $S/week.log; grep -q "week-done WEEK=$((w + 1))" $S/week.log || bad counters; RESUME=; i=$((w + 1)); guest down; continue; fi
  break; done
guest down; r=$(plan list $i | head -1 | cut -d' ' -f2); STAY=$SIDE WEEK=$i DAY=$r bash system/month.sh $M $PV | tee $S/m$n.log
if [ -n "$SIDE" ]; then grep -q WRONG $S/m$n.log && bad month; bash system/savings/side.sh $M $P ${r:-9} | tee $S/side$n.log; tail -1 $S/side$n.log | grep -q 'side-done$' || bad side; guest down
else grep -q 'month-done$' $S/m$n.log || bad month; fi; t run-month-done
