#!/bin/bash
# After the last evening: the balances of the current accounts from OS/360 to a user of VM, as cards. handover.sh [USER], by default SCHALTER.
# The guest must be up. The cards wait in USER's reader; there: READCARD *, then SALDEN (system/counter-screen/salden.exec).
cd "$(dirname "$0")/../.." || exit 1; U=${1:-SCHALTER}; G_=system/mvt/guest; export S=${S:-$PWD/system/work/mvt-run}; mkdir -p $S; . $G_/tk.sh; N=$(wc -c < system/work/machine.log)
cpcmd(){ tmux send-keys -t mvs C-c; sleep .3; tmux send-keys -t mvs C-a 1; sleep .8; k mvs "$1" 1 > /dev/null; k mvs begin 1 > /dev/null; }
./system/bankctl console "/purge $(echo $U | tr A-Z a-z) rdr all" > /dev/null      # an older handover nobody has read
cpcmd "spool 00d to $U class a nocont"
python3 system/giro/jobs.py qausk > $S/qausk.jcl; NOLIST=1 KEEP=1 MAX=60 bash $G_/sub.sh qausk > $S/handover.out; sleep 2; cpcmd 'spool 00d nocont close'; bash $G_/lst.sh $S/qausk.txt > /dev/null
grep -a '^KONTEN AN DEN SCHALTER' $S/qausk.txt || { tail -20 $S/handover.out; exit 1; }
./system/bankctl console "/query rdr $U all" | tail -4 | cut -c1-90
