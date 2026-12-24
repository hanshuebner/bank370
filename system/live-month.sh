#!/bin/bash
# live-month.sh YYYY-MM PREV: a month in which some days are really played at the counters (LIVE in tools/movements.py), as in July 1976:
# the evenings before them, the played days (system/kasse/week.sh), the rest of the month (system/month.sh). PREV: the month before, YYMM. Work files in $S; PLACES as for week.sh.
cd "$(dirname "$0")/.." || exit 1; export S=${S:?}; M=$1; n=${M:2:2}${M:5:2}; PV=$2; W=$S/g$n; P=$S/p$n; G=system/mvt/guest
date_() { python3 -c "import sys; sys.path.insert(0,'tools'); import books; books.set_date('$1')"; }; bad() { echo "$(date +%T) live-month-done WRONG $*"; exit 1; }
days() { grep -h ^evening $W/w$1/plan | cut -d' ' -f3; }; quiet() { until ! ./system/bankctl status | grep -q "in use"; do sleep 5; done; }
f=1; while [ -d $W/w$f ] && [ ! -f $W/w$f/kasse ]; do f=$((f + 1)); done; l=$f; while [ -f $W/w$l/kasse ]; do l=$((l + 1)); done; [ $l -gt $f ] || bad 'no day to play'      # f: the first played day, l: the week after the last one
if [ $f -gt 1 ]; then a=$(days 1 | head -1); b=$(days $((f - 1)) | tail -1); echo "$(date +%T) evenings $a to $b"; quiet; date_ $b; ./system/bankctl advance 18:00 | head -2; bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh > $S/up2.out 2>&1
  python3 system/giro/jobs.py qkat > $S/qkat.jcl; NOLIST=1 KEEP=1 MAX=60 bash $G/sub.sh qkat > $S/qkat.out; bash $G/lst.sh $S/qkat.txt > /dev/null; python3 system/giro/room.py $S/qkat.txt || bad room
  (TOGETHER=1 WEEKLY=1 bash system/savings/parallel.sh $M $P $a $b > $P.a 2>&1; echo "rc $?" >> $P.a) & sp=$!
  : > $W.a; for i in $(seq $((f - 1))); do ONLY=1 TAPES=1 bash system/giro/parallel.sh $W $i >> $W.a 2>&1 || { wait $sp; tail -4 $W.a; bad current accounts; }; done; wait $sp; tail -2 $P.a; cut -c1-160 $W.a | grep 'expected\|WRONG'; grep -q '^rc 0' $P.a || bad savings
  bash $G/mvsdown.sh 2>/dev/null | tail -1; fi
d=$(days $f); quiet; date_ $d; ./system/bankctl advance 07:45 | head -2; bash system/kasse/week.sh $M $PV $f | tee $S/week.log; grep -q "week-done WEEK=$l" $S/week.log || bad counters
bash $G/mvsdown.sh 2>/dev/null | tail -1; r=$(days $l | head -1); STAY=$SIDE WEEK=$l DAY=$r bash system/month.sh $M $PV | tee $S/m$n.log
if [ -n "$SIDE" ]; then grep -q WRONG $S/m$n.log && bad month; bash system/savings/side.sh $M $P $r | tee $S/side$n.log; tail -1 $S/side$n.log | grep -q 'side-done$' || bad side; bash $G/mvsdown.sh 2>/dev/null | tail -1      # SIDE=1: the savings a second time under OS/360
else grep -q 'month-done$' $S/m$n.log || bad month; fi; echo "$(date +%T) live-month-done"
