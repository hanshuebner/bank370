# after-evenings.sh, called by month.sh with the guest up: the loans, the tapes for the counter, room on the packs, measurements, the movements for the counter compared; at a quarter's end the accounts back from tape
G=system/mvt/guest
# OS/360 may stand still (eight times until March 1977, cause unknown). A step whose job had not started yet is done once more after a new start of the guest; anything else stops here. On 31 March 1977 all the rest went into a guest that stood still.
step() { local n; for n in 1 2; do rm -f $S/still; "$@"; [ -e $S/still ] || return 0; echo "OS/360 stood still at: $*"; [ $n = 2 ] || grep -q started $S/still && break
    bash $G/mvsdown.sh > $S/down.out 2>&1; bash $G/mvsup.sh > $S/up.out 2>&1; bash $G/warm.sh cold > $S/up2.out 2>&1; [ "$*" = "bash system/giro/save.sh counter" ] && sed -i 's/^B00100,[0-9-]*,/B00100,,/' sim/tapes/catalogue.csv; done; echo "$(date +%T) month-done AFTER WRONG"; kill $PPID; exit 1; }
L=$S/l${LM:2:2}${LM:5:2}; n=${LM:2:2}${LM:5:2}; python3 system/darlehen/loans.py $LM $L > $L.plan; cat $L.plan; python3 system/darlehen/jobs.py lmon $L > $S/lmon.jcl; python3 system/giro/jobs.py qplatz > $S/qplatz.jcl
[[ $LM < 1976-10 ]] || step bash system/hauptbuch/evenings.sh before $LM
loans() { NOLIST=1 KEEP=1 MAX=200 bash $G/sub.sh lmon; }; step loans > $S/lmon.steps; grep 'stood still\|month-done' $S/lmon.steps; grep "LMON.*RC=\|ABEND" $S/lmon.steps | grep -v RC=0000; bash $G/lst.sh $S/lmon.txt; grep -a "^RATEN\|^NEUE\|^DIFF\|^\*\*\* [A-Z]\|^DARLEHEN V" $S/lmon.txt
step bash system/giro/save.sh loans $(python3 -c "import json; print(json.load(open('sim/clock.json'))['date'])")
NOLIST=1 KEEP=1 MAX=100 bash $G/sub.sh qplatz | grep "QPLATZ.*RC=\|ABEND"; bash $G/lst.sh $S/qplatz.txt
[[ $LM < 1976-10 || $LM = *-12 ]] || step bash system/hauptbuch/evenings.sh after $LM      # December only after the year's interest (system/hauptbuch/README.md)
step bash system/giro/handover.sh
step bash system/giro/save.sh counter
python3 tools/measure.py $LM $S/p$n $S/g$n $S/qplatz.txt
mkdir -p $S/u$n; python3 system/giro/umsatz.py $LM $S/g$n $S/u$n $S/u$PREV > $S/u$n.out 2>&1; mkdir -p $S/chk; hetget -n system/work/tapes/B00100.het $S/chk/p 1 U 0 6120 > /dev/null; hetget -n system/work/tapes/B00100.het $S/chk/g 2 U 0 6288 > /dev/null; python3 system/giro/umsatz.py compare $S/u$n $S/chk/p $S/chk/g
[[ ${LM:5:2} =~ 03|06|09|12 ]] && step bash system/giro/save.sh check $(grep -h 'Current accounts, month-end copy of' sim/tapes/catalogue.csv | tail -1 | cut -d, -f1)
