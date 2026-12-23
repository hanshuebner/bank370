#!/bin/bash
# The load program of decision 61 on the machine. The guest must be up and nothing else running. Works on a copy: KASSE.* and the trial's own directory D.
# test.sh lines N          N terminals (0C0 on) made, put online and given to the guest; load.py plays them (LAST01...)
# test.sh data D           the accounts in D (load.py accounts D) from tape into the counters' file, empty journal
# test.sh open D N YYMMDD  start the counters' program with N terminals; returns when it serves them
# test.sh list D           journal and moved accounts to D/list, then the second calculation
# test.sh away N           terminals taken back
cd "$(dirname "$0")/../.." || exit 1; B=./system/bankctl; G_=system/mvt/guest; export S=${S:?}; . $G_/tk.sh; X=$1; D=$2; N=$3
job() { python3 system/kasse/jobs.py "$@" > $S/$1.jcl && NOLIST=1 KEEP=1 MAX=${MAX:-150} bash $G_/sub.sh $1 > $S/$1.out; bash $G_/lst.sh $S/$1.txt > /dev/null; grep -a "STEP: \|ABEND" $S/$1.out | awk '!x[$0]++' | cut -c1-90; }
case $X in
lines) for i in $(seq 1 $2); do u=$(printf '0C%X' $((i - 1))); $B console "attach $u 3270 $(printf 'LAST%02d' $i)" > /dev/null; $B console "/vary online $u" > /dev/null; $B console "/disable $u" > /dev/null; k mvs "#cp detach $u" 1 .3 > /dev/null; $B console "/attach $u to mvs as $u" | tail -1 | cut -c1-80; k mvs "v $u,online" 1 .3 > /dev/null; done;;
data) python3 system/giro/tape.py system/work/tapes/kasse-trial.aws $D/konten; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1 > /dev/null
  (for i in $(seq 120); do sleep .5; tmux capture-pane -p -t mvs | grep -q "IEF233A" && { sleep .4; $B console 'devinit 481 tapes/kasse-trial.aws ro' > /dev/null; break; }; done) &
  job kdat; wait; grep -a "KONTEN IN DER\|FALSCHE" $S/kdat.txt; k mvs 'v 581,offline' 1 1 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B console 'devinit 481 *' > /dev/null;;
open) python3 system/kasse/jobs.py kasse $4 $N 0C0 $D/karten > $S/kasse.jcl; tmux send-keys -t mvs C-c; $B read $S/kasse.jcl MVS > /dev/null
  for i in $(seq 180); do sleep .4; q=$(tmux capture-pane -p -t mvs | grep -v '^ *$'); grep "BILDSCHIRME\|ABEND\|NOT RUN" <<< "$q" | tail -1 | grep . && break
    r=$(sed -n "s/.* \([0-9][0-9]\) IEC804A.*/\1/p" <<< "$q" | tail -1); [ -n "$r" ] && [ "$r" != "$old" ] && { k mvs "r $r,${ANSWER:-post}" 1 .2 > /dev/null; old=$r; }; done;;      # a terminal without anybody: POST and OS/360 goes on to the next one (DROP leaves out all that follow)
list) job klist; cp $S/klist.txt $D/list; python3 system/kasse/load.py check $D $D/list;;
away) for i in $(seq 1 $2); do u=$(printf '0C%X' $((i - 1))); k mvs "v $u,offline" 1 .3 > /dev/null; $B console "/detach $u from mvs" > /dev/null; done;;      # never varied offline: VM failed at that twice (docs/10-failures.md)
esac
