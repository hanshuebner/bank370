#!/bin/bash
# The current accounts side by side with the paper, under OS/360: parallel.sh DIRECTORY [FIRST-WEEK]. DIRECTORY comes from evenings.py. Needs the guest up
# (system/mvt/guest/mvsup.sh, warm.sh). DRUCK=N prints statements after week N. TAPES=1 writes a tape after every week (save.sh). Week by week: a tape with orders and changes, load, one job per evening, every figure against the plan; at the end every account.
# NACHLAUF=1: evenings of the past once more in data sets of their own, only for the archive (README, "Second copies").
# ONLY=1: one week and no further (a day at the counters, system/kasse/week.sh).
# TEST=1 (with NACHLAUF=1): a trial of new programs; no tape goes into the library.
# When a week does not get through (the initiator of OS/360 may end), the guest is started again, at most twice a week, and goes on with the first evening that is not valid.
cd "$(dirname "$0")/../.." || exit 1; D=$1; W=${2:-1}; B=./system/bankctl; G_=system/mvt/guest; export S=${S:-$PWD/system/work/mvt-run}; mkdir -p $S; A=system/work/tapes/giro.aws; READY=
[ -z "$TEST" ] || A=system/work/tapes/giro-trial.aws      # never the real one: on 1 April 1976 a trial wrote over the orders of 29 to 31 March
again() { grep -h 'S804\|ABEND\|DUPLICATE\|RC=00[01][1-9]' $w/console | sort -u | tail -3; echo "guest started again, week $W goes on with evening $1"; bash $G_/mvsdown.sh > $S/down.out 2>&1 || { tail -1 $S/down.out; exit 1; }; bash $G_/mvsup.sh > $S/up.out 2>&1; bash $G_/warm.sh cold > $S/up2.out 2>&1; READY=; rest; python3 system/giro/room.py $S/qkat.txt || exit 1; }
rest() { local j; for j in qkat qsammel qrest again; do [ $j != again ] || { [ -s $S/qrest.jcl ] || continue; j=qkat; }; python3 system/giro/jobs.py $j $S/qkat.txt > $S/$j.jcl || exit 1; [ -s $S/$j.jcl ] || continue; NOLIST=1 KEEP=1 MAX=60 bash $G_/sub.sh $j > $S/$j.out; bash $G_/lst.sh $S/$j.txt > /dev/null; done; grep -h '^ SCRATCH\|JOB.*QSAMMEL\|^//QSAMMEL' $S/qrest.jcl $S/qsammel.jcl; }      # half-written generations of the evening that was cut off; the packs are read again after they are gone (11 August 1976: too full only because of them)
# the tape with the week's orders is never written over (decision 63): before a new week it goes into the library under a number of its own
keep_orders() { local f=system/work/tapes/giro.week d N; d=$(cat $f 2>/dev/null); if [ -n "$d" ] && [ -f $A ] && ! grep -q "Orders for the current accounts, week to $d" sim/tapes/catalogue.csv; then
    N=$($B tape free "$d"); [ -n "$N" ] && hetupd $A system/work/tapes/$N.het > /dev/null 2>&1 || { echo "orders of $d not kept"; return 1; }
    $B tape note $N "Orders for the current accounts, week to $d$([ -n "$NACHLAUF" ] && [[ $d < 1975-12 ]] && echo ', nachträglich erstellt')" 2005-12-31 'Bahnhofstraße vault'; flock system/work/tapes.lock sed -i "s/^$N,[0-9-]*,/$N,$d,/" sim/tapes/catalogue.csv; echo "orders of the week to $d are kept on $N"; fi
  [ -z "$1" ] || grep ^evening $1/plan | tail -1 | cut -d' ' -f3 > $f; }
submit() { NOLIST=1 KEEP=1 MAX=400 bash $G_/sub.sh "$@" >> $w/console; wait; bash $G_/lst.sh $w/list1 > /dev/null; cat $w/list1 >> $w/list; }
cpu() { local i; for i in 1 2 3; do (. $G_/tk.sh; k mvs '#cp q time' 8 $i) | grep -o 'VIRTCPU= *[0-9:.]*' | tail -1 | tr -dc '0-9:.' | awk -F: '{print $1 * 60 + $2}' > $D/cpu$1; [ -s $D/cpu$1 ] && break; done; }      # computing time of the guest, for tools/runtimes.py
[ -f "$D/w$W/plan" ] || { echo "no plan in $D/w$W: evenings.py did not finish"; exit 1; }
cpu 1
while [ -d "$D/w$W" ]; do w=$D/w$W; files=$(python3 -c "import sys; sys.path.insert(0,'system/giro'); import jobs; print(*jobs.week_files('$w')[1])"); n=$(grep -c ^evening $w/plan); loaded=; first=${FIRST:-1}; [ -n "$FIRST" ] || { : > $w/list; : > $w/console; }; FIRST=     # FIRST=n: go on inside a week that was left
  python3 system/giro/jobs.py wlad $w > $S/wlad.jcl; for i in $(seq $n); do python3 system/giro/jobs.py qtag $w $i > $S/qtag$i.jcl; done; python3 system/giro/jobs.py qdruck > $S/qdruck.jcl; python3 system/giro/jobs.py qpruf > $S/qpruf.jcl
  for try in 1 2 3; do
    [ -n "$READY" ] || { READY=1; $B console '/attach 480 to mvs as 580' > /dev/null; . $G_/mc.sh; . $G_/tk.sh; k mvs 'v 580,online' 1 > /dev/null; }
    J=; [ -n "$loaded" ] || { J=wlad; $B console 'devinit 480 *' > /dev/null; [ -n "$TEST" ] || keep_orders $w || exit 1; python3 system/giro/tape.py $A $(for f in $files; do echo $w/$f; done); $B console "devinit 480 tapes/$(basename $A) ro" > /dev/null
      (for i in $(seq 120); do sleep .5; tmux capture-pane -p -t mvs | grep -q IEF233A && { sleep .4; $B console "devinit 480 tapes/$(basename $A) ro" > /dev/null; break; }; done) & }
    [ "$first" = 0 ] || for i in $(seq $first $n); do J="$J qtag$i"; done
    [ "$W" = "$DRUCK" ] && J="$J qdruck"; [ -f $w/soll ] && J="$J qpruf"; python3 system/giro/jobs.py qkat > $S/qkat.jcl; J="$J qkat"      # the packs after the week
    submit $J; first=$(python3 system/giro/week_check.py $w first); grep -q "IEF280E K 580,GIROEI,WLAD" $w/console && loaded=1
    [ "$first" = 0 ] && break
    # the same abend after the same step a second time: a restart does not help (quarterly closing of 30 June 1976, no room on WORK02)
    grep -a 'STEP: \|IEA700I\|ABEND S' $w/console | grep -a -B1 'IEA700I\|ABEND S' | grep -a 'STEP: ' | sed 's/.*STEP: *\([A-Z0-9]* *[A-Z0-9]*\).*/\1/' | sort | uniq -d | grep . && { echo 'stopped twice after this step: look for the cause'; exit 1; }
    [ $try = 3 ] || again $first; done
  python3 system/giro/week_check.py $w || exit 1
  python3 system/giro/room.py $w/list1 | grep FULL && { echo 'no room for the next evening'; exit 1; }
  # the statements of the week go into the archive before anything of the next week is written over them (decision 63)
  if grep -q '^evening [0-9]* 1976-0*[1-9]\|^evening [0-9]* 197[7-9]' $w/plan || [ -n "$NACHLAUF" ]; then [ -n "$TEST" ] || bash system/giro/save.sh archive $w || exit 1; fi
  if [ -n "$TAPES" ]; then d=$(grep ^evening $w/plan | tail -1 | cut -d' ' -f3); if [ -f $w/soll ] && { [ ! -f $w/kasse ] || [ ! -d $D/w$((W + 1)) ]; }; then bash system/giro/save.sh $d 396 'month-end copy'; else bash system/giro/save.sh $d 35 'Friday copy'; fi || exit 1; fi
  W=$((W + 1)); [ -z "$ONLY" ] || break; done; cpu 2
