: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=$PWD/system/mvt/guest
# lst.sh FILE : close the guest's printer, wait for the new listing, copy to FILE
. $G_/tk.sh; a=$(ls runs/prints/DRUCK3 | wc -l); tmux capture-pane -p -t mvs | grep -q 'MORE\|HOLDING' && tmux send-keys -t mvs C-c
tmux send-keys -t mvs C-a 1; sleep .8; k mvs "spool 00e class d nocont close" 1 >/dev/null; k mvs begin 1 >/dev/null
for i in $(seq 180); do [ $(ls runs/prints/DRUCK3 | wc -l) -gt $a ] && break; sleep .5; done; z=; for i in $(seq 40); do y=$(du -b runs/prints/DRUCK3 | cut -f1); [ "$y" = "$z" ] && break; z=$y; sleep 1; done; ./system/bankctl show DRUCK3 > $1; wc -l $1
