#!/bin/bash
# The current accounts to a tape of the library: save.sh YYYY-MM-DD KEEP-DAYS "KIND" (Friday copy, month-end copy). The guest must be up. Drive BAND2 is 581 there.
# save.sh counter: the last movements of all accounts to the tape for the counter screen (umsatz.exec there).
# save.sh check VOLUME: restore test, needs GIRO.SOLL of the same evening.
cd "$(dirname "$0")/../.." || exit 1; B=./system/bankctl; G_=system/mvt/guest; export S=${S:-$PWD/system/work/mvt-run}; mkdir -p $S; . $G_/tk.sh
job=qsich; D=$1
if [ "$1" = counter ]; then job=quab; V=B00100      # a tape of its own for the way to the counter, written anew every time
  [ -f system/work/tapes/$V.het ] || hetinit -n -d system/work/tapes/$V.het > /dev/null; grep -q ^$V, sim/tapes/catalogue.csv || echo "$V,,Movements for the counter screen,,Machine room" >> sim/tapes/catalogue.csv
elif [ "$1" = check ]; then job=qhol; V=$2; WHERE=$(grep "^$V," sim/tapes/catalogue.csv); [ -n "$WHERE" ] || exit 1; fetch=$(python3 - "$V" <<'P'
import csv, sys
r = next(r for r in csv.DictReader(open('sim/tapes/catalogue.csv', encoding='utf-8')) if r['volume'] == sys.argv[1]); print(r['contents'], r['keep_until'], sep='|')
P
); $B tape note $V "${fetch%|*}" "${fetch#*|}" 'Machine room' > /dev/null
else V=$($B tape free "$D"); [ -n "$V" ] || { echo "no tape"; exit 1; }; fi
$B tape mount BAND2 $V $([ $job = qhol ] || echo ring) || exit 1; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1.5 > /dev/null
python3 system/giro/jobs.py $job $V > $S/$job.jcl
# OS/360 asks for the tape (IEF233A) and waits for the drive to become ready: the tape is put on once more then
(for i in $(seq 160); do sleep .5; tmux capture-pane -p -t mvs | grep -q "IEF233A M 581,$V" && { sleep .5; $B console "devinit 481 tapes/$V.het$([ $job = qhol ] && echo ' noring')" > /dev/null; break; }; done) &
NOLIST=1 KEEP=1 MAX=120 bash $G_/sub.sh $job > $S/$job.out; wait; bash $G_/lst.sh $S/$job.txt > /dev/null
k mvs 'v 581,offline' 1 1.5 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B tape unmount BAND2 > /dev/null
steps=$(grep -a "STEP: ${job^^} .*RC=" $S/$job.txt | sort -u); good=$(echo "$steps" | grep -c 'RC=0000')
if [ $job = qhol ]; then $B tape note $V "${fetch%|*}" "${fetch#*|}" "Bahnhofstraße vault" > /dev/null; grep -a '^KONTEN VERGLICHEN' $S/$job.txt || { echo "$steps"; exit 1; }; exit; fi
if [ $job = quab ]; then [ $good = 2 ] && echo "movements for the counter on tape $V" || { echo "$steps"; exit 1; }; exit; fi
[ $good = 6 ] || { echo "$steps"; echo "tape $V is not good"; exit 1; }
$B tape note $V "Current accounts, $3 of $D" "$(date -d "$D + $2 days" +%F)" "Bahnhofstraße vault" > /dev/null; echo "tape $V: current accounts of $D written, read back and compared"
sed -i "s/^$V,[0-9-]*,/$V,$D,/" sim/tapes/catalogue.csv      # the clock stands at the end of the month while the weeks are caught up
