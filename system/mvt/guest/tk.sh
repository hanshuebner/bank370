: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
k(){ local s=$1 i; tmux capture-pane -p -t $s | grep -q 'c3270>' && { tmux send-keys -t $s Enter; sleep .4; }; for i in 1 2 3 4 5 6; do tmux capture-pane -p -t $s | grep -q 'MORE\.\.\.\|HOLDING\|NOT ACCEPTED' || break; tmux send-keys -t $s C-r; sleep .15; tmux send-keys -t $s C-c; sleep .5; done
 [ -n "$2" ] && tmux send-keys -t $s -l "$2"; tmux send-keys -t $s Enter; sleep ${4:-.9}; tmux capture-pane -p -t $s | grep -v '^ *$' | tail -${3:-6}; }
