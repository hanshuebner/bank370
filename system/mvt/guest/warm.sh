: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=$PWD/system/mvt/guest
# warm.sh [cold] : warm start (cold: the spool is formatted, all jobs are gone), answer N to "SHOULD HASP RERUN"
. $G_/tk.sh; for i in 1 2 3; do tmux capture-pane -p -t mvs | grep -q 'CP READ' && break; tmux send-keys -t mvs C-c; sleep .5; tmux send-keys -t mvs C-a 1; sleep 1; done
timeout 100 bash $G_/mvtipl.sh ${1:-warm} 2>&1 | tail -3; . $G_/mc.sh; L=; for i in $(seq 9); do R=$(tmux capture-pane -p -t con | grep 'SHOULD HASP RERUN' | tail -1 | sed 's/.*\([0-9][0-9]\) SHOULD.*/\1/'); [ -n "$R" ] && [ "$R" != "$L" ] && { L=$R; m "r $R,n" 2 1; i=1; }; sleep 1; done     # one question per job that was running; HASP does nothing until all are answered
. $G_/mc.sh; m "v 009,mstcons" 2 2 >/dev/null; k mvs "d r" 4 6
# the screen console fills up and then every message waits; from here on the line console is enough
k mvs 'v 010,offline' 2 >/dev/null
# one initiator, the jobs must run one after another; the bank's packs BANK03 to BANK05 and WORK02 stand in SYS1.PARMLIB(PRESRES)
k mvs '$pi2' 1 >/dev/null; k mvs '$pi3' 1 >/dev/null
k mvs 'd u,dasd,online' 9 3
