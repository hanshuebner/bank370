# cms.sh SESSION CMD... : type CMS commands into a tmux session one by one, wait for Ready, page through MORE; WAIT = quarter seconds for one command
s=$1; shift
for c in "$@"; do tmux send-keys -t $s C-c; sleep .3; tmux send-keys -t $s -l "$c"; tmux send-keys -t $s Enter
 for i in $(seq 1 ${WAIT:-160}); do sleep .25; T=$(tmux capture-pane -p -t $s); if echo "$T" | grep -q "MORE\.\.\.\|HOLDING"; then echo "$T" | grep -v '^ *$' | sed '1d;$d' | grep -v 'MORE\.\.\.'; tmux send-keys -t $s C-c; sleep .3; continue; fi
  echo "$T" | grep -v '^ *$' | tail -4 | grep -q "^ *Ready" && break; done
 echo "$T" | grep -v '^ *$' | sed '1d;$d' | grep -v 'RUNNING'; done
