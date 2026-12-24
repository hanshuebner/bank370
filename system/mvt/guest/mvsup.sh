: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
# mvsup.sh: log the guest on at OPER (session mvs), give it disks, a real terminal as console 010 (session con), IPL
cd /home/bank370/bank370; . $G_/tk.sh; B=./system/bankctl; pw(){ awk -v k=$1 '$1==k{print $2}' system/work/vm-passwords; }
for f in $($B console '/query rdr mvs all' | sed -n 's/.* SPAREN  *\([0-9]\{4\}\) A PUN.*/\1/p'); do $B console "/change mvs rdr $f class s hold" > /dev/null; done      # given free, but not read before the guest stood still (31 March 1977)
$B console '/purge mvs rdr class a' > /dev/null      # class S are the savings' totals for the general ledger, they wait for the evenings to end (all of them went on 19 and 23 November 1976). Decks left over from before would be read at the start, among others evenings out of turn
tmux new-session -d -s mvs -x 90 -y 30 './system/bankctl terminal OPER'; for i in 1 2 3 4 5 6; do sleep .8; tmux capture-pane -p -t mvs | grep -q 'CP READ' && break; tmux send-keys -t mvs Enter; done
tmux send-keys -t mvs "logon mvs $(pw MVS) noipl" Enter; sleep 1.5; k mvs "" 1; k mvs 'detach 480' 1; k mvs 'query set' 1
for x in "250 150 aspres48.150" "251 151 aspsup48.151" "252 152 spool1.152" "254 154 aspqvs.154" "255 158 perma0.158" "256 159 worka0.159" "257 250 aspdlb.250" "230 130 sorta0.130" "154 153 BANK03" "155 155 BANK04" "156 156 BANK05" "157 157 WORK02"; do set -- $x      # after a start of the machine the packs are not on the drives yet
  [ $1 -gt 200 ] && { $B console "devlist" >/dev/null; tail -80 system/work/machine.log | grep -q "0:0$1 .*$3\|0$1 .*$3" || $B console "attach 0$1 $([ $1 = 230 ] && echo 2314 || echo 3330) mvt/$3.cckd" >/dev/null; }        # 154 to 157 are the bank's own packs and always there
  $B console "/vary online $1" >/dev/null; $B console "/attach $1 to mvs as $2" | tail -1 | cut -c1-70; done
k mvs "detach 010" 1 >/dev/null      # after a trial with terminals VM may have put one of them there: then OS/360 has no console (wait state 021)
$B console "/disable 1cb" | tail -1; $B console "/attach 1cb to mvs as 010" | tail -1
tmux new-session -d -s con -x 90 -y 30 './system/bankctl terminal PROG2'; sleep 1.5; k mvs 'ipl 150' 4 5; tmux capture-pane -p -t con | grep -v '^ *$' | tail -20
