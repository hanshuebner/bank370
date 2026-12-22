: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
# mvtipl.sh [warm|cold] : IPL MVT in the guest and start HASP; needs mvsup.sh first (sessions mvs, con)
. $G_/tk.sh; . $G_/mc.sh; H=${1:-warm}
until_con(){ for i in $(seq 1 25); do v | grep -q "$1" && return 0; sleep .8; done; echo "TIMEOUT con $1"; v | tail -5; exit 1; }
until_mvs(){ for i in $(seq 1 40); do tmux capture-pane -p -t mvs | grep -q "$1" && return 0; tmux capture-pane -p -t mvs | grep -q 'MORE\.\.\.\|HOLDING' && tmux send-keys -t mvs C-c; sleep .8; done; echo "TIMEOUT mvs $1"; tmux capture-pane -p -t mvs | tail -8; exit 1; }
tmux capture-pane -p -t mvs | grep -q 'CP READ' || { tmux send-keys -t mvs C-a 1; sleep 1; }
tmux capture-pane -p -t mvs | grep -q 'MORE\.\.\.' && { tmux send-keys -t mvs C-c; sleep .5; tmux send-keys -t mvs C-a 1; sleep 1; }
k mvs "set isam on" 1 >/dev/null; k mvs "set timer real" 1 >/dev/null; k mvs "system reset" 1 >/dev/null; k mvs "ipl 150" 1 2 >/dev/null
until_con IEA101A; tmux send-keys -t con Enter; until_con 'IEE116A\|IEE114A'
D=$(date -d "$(python3 -c "import json;print(json.load(open('sim/clock.json'))['date'])")" +%y.%j)
tmux send-keys -t con "r 0,date=$D,clock=08.10.00,auto=n$([ $H = cold ] && echo ",q=(,f)")" Enter; sleep 3
until_con 'IEE600I\|WAITING'; m "k s,ref" 1.2 1; m "k s,del=rd,seg=10,con=n,rnum=05,rtme=001" 1.5 1 >/dev/null
[ $H = cold ] && { sleep 1; v | grep -q IEF423A && { N=$(v | grep IEF423A | tail -1 | grep -o '[0-9][0-9] IEF423A' | cut -c1-2); m "r $N,u" 4 1 >/dev/null; }; }
tmux send-keys -t mvs C-c; until_mvs 'RECORDING NOT'; for i in 1 2 3 4 5 6; do R=$(k mvs "d r" 9 2 | grep 'REPLY IDS' | tail -1 | grep -o '[0-9][0-9] *$' | tr -d ' '); [ -n "$R" ] && break; done
m "r $R,$([ $H = cold ] && echo format || echo warm),noreq" 1 1 >/dev/null; until_mvs 'ALL AVAILABLE'; tmux capture-pane -p -t mvs | grep -v '^ *$' | tail -4
