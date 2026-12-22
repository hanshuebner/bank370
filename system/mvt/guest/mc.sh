: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
v(){ tmux capture-pane -p -t con | grep -v '^ *$'; }
# m COMMAND [WAIT] [LINES] : type at the MVT console
m(){ tmux send-keys -t con C-r; sleep .15; tmux send-keys -t con Home; tmux send-keys -t con -l "$(printf '%-45s' "$1")"; tmux send-keys -t con Enter; sleep ${2:-2}; v | tail -${3:-22}; echo ----; }
