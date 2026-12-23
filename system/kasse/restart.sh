#!/bin/bash
# restart.sh DAY N DIR [LIVE]: VM or OS/360 has failed while the counters are open. One command, also for the operator: VM if it does not answer, OS/360, the lines, the counters' program with the journal of DAY (YYMMDD).
# N terminals, cards with the staff in DIR/karten. The evening's or anybody else's work under OS/360 is not repeated.
cd "$(dirname "$0")/../.." || exit 1; export S=${S:-$PWD/system/work/mvt-run}; G=system/mvt/guest; B=./system/bankctl; t0=$(date +%s); say() { echo "$(( $(date +%s) - t0 )) s: $*"; }
tmux kill-session -t mvs 2> /dev/null; tmux kill-session -t con 2> /dev/null
if $B console '/query time' | grep -q 'TIME IS' && [ -z "$HARD" ]; then $B console '/query names' | grep -q 'MVS ' && bash $G/mvsdown.sh > $S/restart.out 2>&1
else say 'VM does not answer, it is started again'; systemctl restart bank370 > $S/restart.out 2>&1; $B console '/query time' | grep -q 'TIME IS' || { say 'VM DOES NOT START'; tail -5 $S/restart.out; exit 1; }; say 'VM is up'; fi
bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh cold > $S/up2.out 2>&1; grep -q 'NO OUTSTANDING REQUESTS' $S/up2.out || { say 'OS/360 DOES NOT START'; tail -20 $S/up2.out; exit 1; }; say 'OS/360 is up'
bash system/kasse/test.sh lines $2; say 'lines connected'
LIVE=${4:-live} timeout 90 bash system/kasse/test.sh open $3 $2 $1; say 'the counters are open'
