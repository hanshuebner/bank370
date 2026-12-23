#!/bin/bash
# logon.sh USER CMD... : log a savings user (SPTEST for trials, SPAREN) on at SYSPROG, type the commands (cms.sh), log off. Never while evenings or a month-end run: they use the same terminal.
cd "$(dirname "$0")/../.." || exit 1; U=$1; shift; t=sparlive; pw(){ awk -v k=$1 'NF==2&&$1==k{print $2}' system/work/vm-passwords; }
has(){ tmux capture-pane -p -t $t | grep -q "$1"; }
tmux has-session -t =parallel 2>/dev/null && { echo 'the savings evenings are running'; exit 1; }
tmux kill-session -t =$t 2>/dev/null; tmux new-session -d -s $t -x 90 -y 30 './system/bankctl terminal SYSPROG'
for i in 1 2 3 4 5 6 7 8; do sleep 1; has 'CP READ' && break; tmux send-keys -t $t Enter; done
tmux send-keys -t $t "logon $U $(pw $U) noipl" Enter; sleep 2.5; for i in 1 2; do tmux send-keys -t $t C-c; sleep .4; done
tmux send-keys -t $t 'cp define storage 12m' Enter; sleep 1.5; tmux send-keys -t $t 'cp ipl cms' Enter; sleep 2; tmux send-keys -t $t Enter; sleep 1.5
[ -n "$PRE" ] && eval "$PRE"      # for example: give the user a tape
WAIT=${WAIT:-480} bash system/savings/cms.sh $t "$@"; tmux send-keys -t $t C-c; sleep .3; tmux send-keys -t $t 'cp logoff' Enter; sleep 2; tmux kill-session -t =$t
