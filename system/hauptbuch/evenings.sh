#!/bin/bash
# The general ledger after a month's evenings (system/after-evenings.sh, guest up, nothing else running). evenings.sh before|after YYYY-MM
# before: the totals of the loans as they stood until the last evening. after: the loans with the month's run, the savings' totals that wait in MVS's reader (savings/hauptaus.exec), then the ledger evening by evening and compared with the books.
# A fault here is told and stops nothing: until 1977 the paper is in charge.
cd "$(dirname "$0")/../.." || exit 1; export S=${S:?}; M=$2; n=${M:2:2}${M:5:2}; G=system/mvt/guest; H=$S/h$n; J=system/hauptbuch/jobs.py; B=./system/bankctl
old=$(cat system/work/ledger.day); read -r last _ < <(tail -1 $S/p$n/plan.csv | tr , ' '); new=${last:2:2}${last:5:2}${last:8:2}
j() { python3 $J "$@" > $S/$1.jcl || return 1; NOLIST=1 KEEP=1 MAX=200 bash $G/sub.sh $1 > $S/$1.out; bash $G/lst.sh $S/$1.txt > /dev/null; grep "STEP: \|ABEND" $S/$1.out | grep -v 'RC=0000' | sort -u | cut -c1-90; grep -a '^\*\*\* [A-Z]' $S/$1.txt; [ ! -e $S/still ] || exit 1; }
case $1 in
before) if [ system/hauptbuch/hbuch.cobol -nt system/work/ledger.day ] || [ system/hauptbuch/hsumme.cobol -nt system/work/ledger.day ]; then j hueb; fi; j hdarl $old;;      # changed programs are compiled first
after) [ -n "$AGAIN" ] || j hdarl $new; python3 system/hauptbuch/vouchers.py evenings $M $S/g$n $S/p$n $H || exit 1
  F=$($B console '/query rdr mvs all' | sed -n 's/.*SPAREN  *\([0-9]\{4\}\) .*PUN.*/\1/p'); echo "$(wc -w <<< "$F") weeks of savings totals wait"
  for f in $F; do (. $G/tk.sh; k mvs "#cp change rdr $f class a nohold" 1 1; k mvs '#cp ready 00c' 1 1) > /dev/null; for i in $(seq 40); do sleep .5; tmux capture-pane -p -t mvs | grep -q 'IS PURGED' && break; done; sleep 2; done      # one after the other: a second deck beside a running job has stopped OS/360 before
  bash $G/lst.sh $S/hspar.txt > /dev/null; grep -a 'ABEND\|IEF45[0-9]I' $S/hspar.txt
  D=(); while read -r d w _; do D+=("$d:$w$([ $d = $new ] && echo :$new)"); done < $H/plan
  [ -z "$ONEDAY" ] || { python3 system/hauptbuch/vouchers.py vouchers $M > $H/$new.belege; echo "$new $new $(tail -1 $H/plan | cut -d" " -f3-)" > $H/plan; D=("$new:$new:$new"); }      # ONEDAY=1: the month as one day (October 1976, trial)
  j hwoche $old $old $H "${D[@]}"; python3 system/hauptbuch/compare.py $S/hwoche.txt $M $H/plan && echo $new > system/work/ledger.day; cp $S/hwoche.txt $H/listing;;
esac
