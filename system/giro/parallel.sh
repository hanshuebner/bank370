#!/bin/bash
# The current accounts side by side with the paper, under OS/360: parallel.sh DIRECTORY [FIRST-WEEK]. DIRECTORY comes from evenings.py. Needs the guest up
# (system/mvt/guest/mvsup.sh, warm.sh). Week by week: a tape with orders and changes, load, one job per evening, every figure against the plan; at the end every account.
cd "$(dirname "$0")/../.." || exit 1; D=$1; W=${2:-1}; B=./system/bankctl; G_=system/mvt/guest; export S=${S:-$PWD/system/work/mvt-run}; mkdir -p $S; A=system/work/tapes/giro.aws
READY=; $B console '/attach 480 to mvs as 580' > /dev/null
while [ -d "$D/w$W" ]; do w=$D/w$W; files=$(python3 -c "import sys; sys.path.insert(0,'system/giro'); import jobs; print(*jobs.week_files('$w')[1])"); n=$(grep -c ^evening $w/plan)
  $B console 'devinit 480 *' > /dev/null; python3 system/giro/tape.py $A $(for f in $files; do echo $w/$f; done); $B console 'devinit 480 tapes/giro.aws ro' > /dev/null
  J=wlad; python3 system/giro/jobs.py wlad $w > $S/wlad.jcl; for i in $(seq $n); do python3 system/giro/jobs.py qtag $w $i > $S/qtag$i.jcl; J="$J qtag$i"; done; [ -f $w/soll ] && { python3 system/giro/jobs.py qpruf > $S/qpruf.jcl; J="$J qpruf"; }
  . $G_/mc.sh; . $G_/tk.sh; [ -n "$READY" ] || { READY=1; k mvs 'v 580,online' 1 > /dev/null; }
  (for i in $(seq 120); do sleep .5; tmux capture-pane -p -t mvs | grep -q IEF233A && { sleep .4; $B console 'devinit 480 tapes/giro.aws ro' > /dev/null; break; }; done) &
  NOLIST=1 KEEP=1 MAX=400 bash $G_/sub.sh $J > $w/console; wait; bash $G_/lst.sh $w/list > /dev/null
  python3 system/giro/week_check.py $w || exit 1; W=$((W + 1)); done
