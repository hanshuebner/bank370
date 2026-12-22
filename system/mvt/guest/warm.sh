: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=$PWD/system/mvt/guest
# warm.sh : warm start, answer N to "SHOULD HASP RERUN"
. $G_/tk.sh; for i in 1 2 3; do tmux capture-pane -p -t mvs | grep -q 'CP READ' && break; tmux send-keys -t mvs C-c; sleep .5; tmux send-keys -t mvs C-a 1; sleep 1; done
timeout 60 bash $G_/mvtipl.sh warm 2>&1 | tail -3; . $G_/mc.sh; for i in 1 2 3 4 5 6; do R=$(tmux capture-pane -p -t con | grep 'SHOULD HASP RERUN' | tail -1 | sed 's/.*\([0-9][0-9]\) SHOULD.*/\1/'); [ -n "$R" ] && { m "r $R,n" 2 1; break; }; sleep 1; done
. $G_/mc.sh; m "v 009,mstcons" 2 2 >/dev/null; k mvs "d r" 4 6
