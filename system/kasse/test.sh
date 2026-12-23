#!/bin/bash
# The load program of decision 61 on the machine. The guest must be up and nothing else running. Works on a copy: KASSE.* and the trial's own directory D.
# test.sh lines N          N terminals (load.py places) made, put online and given to the guest; from 32 on the head office's: only in the evening. Above 16 the guest needs the system pack with 48 displays (mvt/iogen)
# test.sh data D           the accounts in D (load.py accounts D) from tape into the counters' file, empty journal
# test.sh data D only     the same, but the journal stays: as if the pack with the accounts had been lost
# test.sh open D N YYMMDD  (LIVE=live: stopped checks from kmorg) start the counters' program with N terminals; returns when it serves them
# test.sh list D           journal and moved accounts to D/list, then the second calculation
# test.sh away N           terminals taken back
cd "$(dirname "$0")/../.." || exit 1; B=./system/bankctl; G_=system/mvt/guest; export S=${S:?}; . $G_/tk.sh; X=$1; D=$2; N=$3
job() { python3 system/kasse/jobs.py "$@" > $S/$1.jcl && NOLIST=1 KEEP=1 MAX=${MAX:-150} bash $G_/sub.sh $1 > $S/$1.out; bash $G_/lst.sh $S/$1.txt > /dev/null; grep -a "STEP: \|ABEND" $S/$1.out | awk '!x[$0]++' | cut -c1-90; }
case $X in
lines) python3 system/kasse/load.py places $S $2 | tail -n +$((${3:-0} + 1)) > $S/places      # lines N FROM: the first FROM are there already
    while read u v name; do case $name in LAST*) echo "attach $u 3270 $name";; PROG*) ;; *) echo "/detach $u from schalter";; esac; done < $S/places | $B console - > $S/lines.out; sleep 2
    while read u v name; do tmux send-keys -t mvs -l "#cp detach $v"; tmux send-keys -t mvs Enter; sleep .25; k mvs "" 1 0 > /dev/null; done < $S/places
    while read u v name; do echo "/vary online $u"; echo "/disable $u"; echo "/attach $u to mvs as $v"; done < $S/places | $B console - >> $S/lines.out
    while read a; do k mvs "v ($a),online" 1 .8 > /dev/null; done < <(cut -d' ' -f2 $S/places | paste -sd,,,,,,,'\n')
    $B console '/query graf' | grep "TO MVS" > $S/graf; while read u v name; do grep -q "GRAF $u ATTACH TO MVS  *$v" $S/graf || echo "$name ($u) is not connected"; done < $S/places; echo "$(wc -l < $S/graf) terminals at OS/360, its console included";;
data) python3 system/giro/tape.py system/work/tapes/kasse-trial.aws $D/konten; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1 > /dev/null
  (for i in $(seq 120); do sleep .5; tmux capture-pane -p -t mvs | grep -q "IEF233A" && { sleep .4; $B console 'devinit 481 tapes/kasse-trial.aws ro' > /dev/null; break; }; done) &
  job kdat $3; wait; grep -a "KONTEN IN DER\|FALSCHE" $S/kdat.txt; k mvs 'v 581,offline' 1 1 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B console 'devinit 481 *' > /dev/null;;
open) python3 system/kasse/jobs.py kasse $4 $N $D/karten $LIVE > $S/kasse.jcl; tmux send-keys -t mvs C-c; $B read $S/kasse.jcl MVS > /dev/null
  for i in $(seq 500); do sleep .4; q=$(tmux capture-pane -p -t mvs | grep -v '^ *$'); grep "BILDSCHIRME\|ABEND\|NOT RUN" <<< "$q" | tail -1 | grep . && break
    r=$(sed -n "s/.* \([0-9][0-9]\) IEC804A.*/\1/p" <<< "$q" | tail -1); [ -n "$r" ] && [ "$r" != "$old" ] && { k mvs "r $r,${ANSWER:-post}" 1 .2 > /dev/null; old=$r; }; done; grep -q BILDSCHIRME <<< "$q";;      # a terminal without anybody: POST and OS/360 goes on to the next one (DROP leaves out all that follow)
list) job klist; cp $S/klist.txt $D/list; python3 system/kasse/load.py check $D $D/list;;
away) python3 system/kasse/load.py places $S $2 > $S/places; while read u v name; do k mvs "v $v,offline" 1 .3 > /dev/null; $B console "/detach $u from mvs" > /dev/null
    case $name in PROG*) $B console "/enable $u" > /dev/null;; esac; done < $S/places; $B places;;      # the head office gets its terminals back. Never varied offline: VM failed at that twice (docs/10-failures.md)
esac
