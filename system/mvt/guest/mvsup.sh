: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
# mvsup.sh: log the guest on at OPER (session mvs), give it disks, a real terminal as console 010 (session con), IPL
cd /home/bank370/bank370; . $G_/tk.sh; B=./system/bankctl; pw(){ awk -v k=$1 '$1==k{print $2}' system/work/vm-passwords; }
tmux new-session -d -s mvs -x 90 -y 30 './system/bankctl terminal OPER'; for i in 1 2 3 4 5 6; do sleep .8; tmux capture-pane -p -t mvs | grep -q 'CP READ' && break; tmux send-keys -t mvs Enter; done
tmux send-keys -t mvs "logon mvs $(pw MVS) noipl" Enter; sleep 1.5; k mvs "" 1; k mvs 'detach 480' 1; k mvs 'query set' 1
for x in "250 150" "251 151" "252 152" "254 154" "255 158" "256 159" "257 250" "230 130"; do set -- $x; $B console "/vary online $1" >/dev/null; $B console "/attach $1 to mvs as $2" | tail -1 | cut -c1-70; done
$B console "/disable 1cb" | tail -1; $B console "/attach 1cb to mvs as 010" | tail -1
tmux new-session -d -s con -x 90 -y 30 './system/bankctl terminal PROG2'; sleep 1.5; k mvs 'ipl 150' 4 5; tmux capture-pane -p -t con | grep -v '^ *$' | tail -20
