# after-evenings.sh, called by month.sh with the guest up: the loans, the tapes for the counter, room on the packs, measurements, the movements for the counter compared; at a quarter's end the accounts back from tape
G=system/mvt/guest; L=$S/l${LM:2:2}${LM:5:2}; n=${LM:2:2}${LM:5:2}; python3 system/darlehen/loans.py $LM $L > $L.plan; cat $L.plan; python3 system/darlehen/jobs.py lmon $L > $S/lmon.jcl; python3 system/giro/jobs.py qplatz > $S/qplatz.jcl
[[ $LM < 1976-10 ]] || bash system/hauptbuch/evenings.sh before $LM
NOLIST=1 KEEP=1 MAX=200 bash $G/sub.sh lmon | grep "LMON.*RC=\|ABEND" | grep -v RC=0000; bash $G/lst.sh $S/lmon.txt; grep -a "^RATEN\|^NEUE\|^DIFF\|^\*\*\* [A-Z]\|^DARLEHEN V" $S/lmon.txt
bash system/giro/save.sh loans $(python3 -c "import json; print(json.load(open('sim/clock.json'))['date'])")
NOLIST=1 KEEP=1 MAX=100 bash $G/sub.sh qplatz | grep "QPLATZ.*RC=\|ABEND"; bash $G/lst.sh $S/qplatz.txt
[[ $LM < 1976-10 || $LM = *-12 ]] || bash system/hauptbuch/evenings.sh after $LM      # December only after the year's interest (system/hauptbuch/README.md)
bash system/giro/handover.sh
bash system/giro/save.sh counter
python3 tools/measure.py $LM $S/p$n $S/g$n $S/qplatz.txt
mkdir -p $S/u$n; python3 system/giro/umsatz.py $LM $S/g$n $S/u$n $S/u$PREV > $S/u$n.out 2>&1; mkdir -p $S/chk; hetget -n system/work/tapes/B00100.het $S/chk/p 1 U 0 6120 > /dev/null; hetget -n system/work/tapes/B00100.het $S/chk/g 2 U 0 6288 > /dev/null; python3 system/giro/umsatz.py compare $S/u$n $S/chk/p $S/chk/g
[[ ${LM:5:2} =~ 03|06|09|12 ]] && bash system/giro/save.sh check $(grep -h 'Current accounts, month-end copy of' sim/tapes/catalogue.csv | tail -1 | cut -d, -f1)
