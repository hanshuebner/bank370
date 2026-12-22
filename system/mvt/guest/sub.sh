: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
# sub.sh JOB... : submit decks, follow the messages until all have ended
. $G_/tk.sh; tmux send-keys -t mvs C-c; sleep .5; tmux send-keys -t mvs C-c; sleep .5; for j in "$@"; do [ -f $S/$j.jcl ] && [ -n "$KEEP" ] || python3 system/mvt/jobs.py $j > $S/$j.jcl; ./system/bankctl read $S/$j.jcl MVS >/dev/null; done; n=$#; e=0; : > $S/sub.log
for i in $(seq 1 ${MAX:-70}); do sleep .8; tmux capture-pane -p -t mvs | grep -q "VM READ" && tmux send-keys -t mvs Enter; tmux capture-pane -p -t mvs | grep -v '^ *$' >> $S/sub.log; tmux capture-pane -p -t mvs | grep -q 'MORE\.\.\.\|HOLDING' && tmux send-keys -t mvs C-c
e=$(grep -c 'IEF404I\|END EXEC\|NOT RUN\|PURGED' <(sort -u $S/sub.log)); [ $(sort -u $S/sub.log | grep -c 'JOB .* PURGED\|IS PURGED') -ge $n ] && break; done; awk '!x[$0]++' $S/sub.log | grep -v 'RUNNING\|OPER \|File  ' | tail -${LINES_:-40}
# the listing goes to DRUCK3 (program development) and to $S/list.txt
if [ -z "$NOLIST" ]; then b=$(ls runs/prints/DRUCK3 2>/dev/null | wc -l); tmux send-keys -t mvs C-a 1; sleep .8; k mvs "spool 00e class d nocont close" 1 >/dev/null; k mvs begin 1 >/dev/null
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do ./system/bankctl show DRUCK3 > $S/list.new 2>/dev/null; cmp -s $S/list.new $S/list.txt || [ ! -s $S/list.new ] || break; sleep .7; done; sleep .5; ./system/bankctl show DRUCK3 > $S/list.txt; wc -l $S/list.txt; fi
