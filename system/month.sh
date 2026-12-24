#!/bin/bash
# WEEK=5 DAY=1976-06-08: only from there on; the days before were played at the counters (system/kasse/week.sh)
# month.sh YYYY-MM PREV (last month as YYMM): a whole month on the machine: the clock once, then savings and current accounts at the same time, then loans, tapes, comparisons
cd "$(dirname "$0")/.." || exit 1; export S=${S:?a directory for work files, with pYYMM and gYYMM from parallel.py and evenings.py}; M=$1; n=${M:2:2}${M:5:2}; G=system/mvt/guest; export LM=$M PREV=$2 TAPES=1; t() { echo "$(date +%T) $*"; }
last=$(tail -1 $S/p$n/plan.csv | cut -d, -f1); [ -f $S/g$n/w1/plan ] || { echo "no plan"; echo month-done WRONG; exit 1; }
until ! ./system/bankctl status | grep -q "in use"; do sleep 5; done; ./system/bankctl staff come > /dev/null; t clock; python3 -c "import sys; sys.path.insert(0,'tools'); import books; books.set_date('$last')"; STAFF=stay ./system/bankctl advance 18:00 | head -3; ./system/bankctl staff home > /dev/null      # the imitated staff works through the fast days and is gone before OS/360 comes
t guest; bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh > $S/up2.out 2>&1
[ -z "$EINS" ] || { python3 system/giro/jobs.py eins $EINS > $S/eins.jcl; NOLIST=1 KEEP=1 MAX=60 bash $G/sub.sh eins | grep "EINS .*RC=" | grep -v "RC=000[04]" && { t month-done COMPILE WRONG; exit 1; }; bash $G/lst.sh $S/eins.txt > /dev/null; }
# is there room for the evenings? On 1 March 1976 there was not, and nobody had looked
python3 system/giro/jobs.py qkat > $S/qkat.jcl; NOLIST=1 KEEP=1 MAX=60 bash $G/sub.sh qkat > $S/qkat.out; bash $G/lst.sh $S/qkat.txt > /dev/null; python3 system/giro/room.py $S/qkat.txt $([[ ${M:5:2} =~ 03|06|09|12 ]] && echo closing) || { t month-done NO ROOM; exit 1; }
if [ -n "$WEEK" ] && [ ! -d $S/g$n/w$WEEK ]; then cat $S/day-$last/savings.out > $S/p$n.out; r=0; else      # the last day was played at the counters as well: no evenings are left
t runs; (TOGETHER=1 WEEKLY=1 bash system/savings/parallel.sh $M $S/p$n $DAY > $S/p$n.out 2>&1; echo "savings ended $(date +%T)" >> $S/p$n.out) & SP=$!
bash system/giro/parallel.sh $S/g$n $WEEK > $S/g$n.out 2>&1; r=$?; t giro ended; wait $SP; fi; tail -4 $S/p$n.out | cut -c1-200; [ ! -f $S/g$n.out ] || cut -c1-200 $S/g$n.out | grep "WRONG\|ANDERS\|again\|expected" 
grep -q 'Interest figure compared.* 0 different' $S/p$n.out || { echo month-done SAVINGS WRONG; exit 1; }; [ $r = 0 ] || { echo month-done GIRO WRONG; exit 1; }
t after; bash system/after-evenings.sh; [ -z "$STAY" ] || exit 0      # STAY=1: the guest stays up, for more work
bash $G/mvsdown.sh 2>/dev/null | tail -1; t month-done
