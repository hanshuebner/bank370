#!/bin/bash
# The current accounts to a tape of the library: save.sh YYYY-MM-DD KEEP-DAYS "KIND" (Friday copy, month-end copy). The guest must be up. Drive BAND2 is 581 there.
# save.sh counter: the last movements of all accounts to the tape for the counter screen (umsatz.exec there).
# save.sh loans YYYY-MM-DD: the loans (DARL.STAMM), month-end copy.
# save.sh savings YYYY-MM-DD: the savings accounts and the rates of OS/360 (SPAR.STAMM, SPAR.SATZ).
# save.sh check VOLUME: restore test, needs GIRO.SOLL of the same evening.
# save.sh archive WEEK-DIRECTORY: the week's statements to a tape of the archive (decision 63). save.sh start VOLUME: the state of a month-end tape as the beginning of NACHLAUF=1; compare VOLUME: its state against a later month-end tape.
cd "$(dirname "$0")/../.." || exit 1; B=./system/bankctl; G_=system/mvt/guest; export S=${S:-$PWD/system/work/mvt-run}; mkdir -p $S; . $G_/tk.sh
job=qsich; D=$1; X=$2
if [ "$1" = counter ]; then job=quab; V=B00100      # a tape of its own for the way to the counter; the reel written before goes into the archive under a new number (decision 63)
  W=$(grep "^$V,[0-9]" sim/tapes/catalogue.csv | cut -d, -f2); if [ -n "$W" ] && [ -f system/work/tapes/$V.het ]; then N=$($B tape free "$W"); [ -n "$N" ] || exit 1
    mv system/work/tapes/$V.het system/work/tapes/$N.het; $B tape note $N "Movements for the counter screen of $W" 2005-12-31 'Bahnhofstraße vault'; flock system/work/tapes.lock sed -i "s/^$N,[0-9-]*,/$N,$W,/" sim/tapes/catalogue.csv; echo "the reel of $W is kept as $N"; fi
  [ -f system/work/tapes/$V.het ] || hetinit -n -d system/work/tapes/$V.het > /dev/null; grep -q ^$V, sim/tapes/catalogue.csv || echo "$V,,Movements for the counter screen,,Machine room" >> sim/tapes/catalogue.csv
elif [ "$1" = archive ]; then job=qarch; days=($(grep ^evening $2/plan | cut -d' ' -f3)); D=${days[-1]}; V=$($B tape free "$D"); [ -n "$V" ] || { echo "no tape"; exit 1; }
elif [ "$1" = loans ] || [ "$1" = savings ]; then job=qdarl; [ $1 = loans ] || job=qspar; D=$2; V=$($B tape free "$D"); [ -n "$V" ] || { echo "no tape"; exit 1; }
elif [ "$1" = check ] || [ "$1" = start ] || [ "$1" = compare ]; then job=qhol; [ $1 = start ] && job=nidx; [ $1 = compare ] && job=nvgl; V=$2; WHERE=$(grep "^$V," sim/tapes/catalogue.csv); [ -n "$WHERE" ] || exit 1; fetch=$(python3 - "$V" <<'P'
import csv, sys
r = next(r for r in csv.DictReader(open('sim/tapes/catalogue.csv', encoding='utf-8')) if r['volume'] == sys.argv[1]); print(r['contents'], r['keep_until'], sep='|')
P
); $B tape note $V "${fetch%|*}" "${fetch#*|}" 'Machine room' > /dev/null
else V=$($B tape free "$D"); [ -n "$V" ] || { echo "no tape"; exit 1; }; fi
RO=; case $job in qhol|nidx|nvgl) RO=1;; esac
$B tape mount BAND2 $V $([ -n "$RO" ] || echo ring) || exit 1; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1.5 > /dev/null
python3 system/giro/jobs.py $job $([ $job = qarch ] && echo $X) $V > $S/$job.jcl
# OS/360 asks for the tape (IEF233A) and waits for the drive to become ready: the tape is put on once more then
(for i in $(seq 160); do sleep .5; tmux capture-pane -p -t mvs | grep -q "IEF233A M 581,$V" && { sleep .5; $B console "devinit 481 tapes/$V.het$([ -n "$RO" ] && echo ' noring')" > /dev/null; break; }; done) &
NOLIST=1 KEEP=1 MAX=120 bash $G_/sub.sh $job > $S/$job.out; wait; bash $G_/lst.sh $S/$job.txt > /dev/null
k mvs 'v 581,offline' 1 1.5 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B tape unmount BAND2 > /dev/null
steps=$(grep -a "STEP: ${job^^} .*RC=" $S/$job.txt | sort -u); good=$(echo "$steps" | grep -c 'RC=0000')
if [ $job = qhol ]; then $B tape note $V "${fetch%|*}" "${fetch#*|}" "Bahnhofstraße vault" > /dev/null; grep -a '^KONTEN VERGLICHEN' $S/$job.txt || { echo "$steps"; exit 1; }; exit; fi
if [ $job = nidx ]; then $B tape note $V "${fetch%|*}" "${fetch#*|}" "Bahnhofstraße vault" > /dev/null; echo "$steps"; [ $good = 4 ] || exit 1; echo "start of the rerun: tape $V"; exit; fi
if [ $job = nvgl ]; then $B tape note $V "${fetch%|*}" "${fetch#*|}" "Bahnhofstraße vault" > /dev/null; echo "$steps"; grep -a "RECORDS COMPARED\|NOT EQUAL\|IEB2[0-9]*I" $S/$job.txt | sort | uniq -c | head; [ $good = 2 ] || exit 1; echo "rerun and tape $V are the same, record by record"; exit; fi
if [ $job = qarch ]; then [ $good = 2 ] || { echo "$steps"; echo "archive tape $V is not good"; exit 1; }
  $B tape note $V "Statements of the current accounts, ${days[0]} to $D$([ -n "$NACHLAUF" ] && echo ', nachträglich erstellt')" "$D" "Bahnhofstraße vault"; flock system/work/tapes.lock sed -i "s/^$V,[0-9-]*,/$V,$D,/" sim/tapes/catalogue.csv
  echo "archive tape $V: statements of ${days[0]} to $D written, read back and compared"; exit; fi
if [ $job = qdarl ]; then [ $good = 2 ] || { echo "$steps"; echo "tape $V is not good"; exit 1; }
  $B tape note $V "Loans, month-end copy of $D" "$(date -d "$D + 396 days" +%F)" "Bahnhofstraße vault" > /dev/null; flock system/work/tapes.lock sed -i "s/^$V,[0-9-]*,/$V,$D,/" sim/tapes/catalogue.csv; echo "tape $V: loans of $D written, read back and compared"; exit; fi
if [ $job = qspar ]; then [ $good = 4 ] || { echo "$steps"; echo "tape $V is not good"; exit 1; }
  $B tape note $V "Savings accounts, copy of $D from OS/360" "$(date -d "$D + 396 days" +%F)" "Bahnhofstraße vault" > /dev/null; flock system/work/tapes.lock sed -i "s/^$V,[0-9-]*,/$V,$D,/" sim/tapes/catalogue.csv; echo "tape $V: savings accounts of $D written, read back and compared"; exit; fi
if [ $job = quab ]; then [ $good = 2 ] && echo "movements for the counter on tape $V" || { echo "$steps"; exit 1; }; exit; fi
[ $good = 6 ] || { echo "$steps"; echo "tape $V is not good"; exit 1; }
$B tape note $V "Current accounts, $3 of $D" "$(date -d "$D + $2 days" +%F)" "Bahnhofstraße vault" > /dev/null; echo "tape $V: current accounts of $D written, read back and compared"
flock system/work/tapes.lock sed -i "s/^$V,[0-9-]*,/$V,$D,/" sim/tapes/catalogue.csv      # the clock stands at the end of the month while the weeks are caught up
