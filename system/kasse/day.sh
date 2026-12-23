#!/bin/bash
# A day at the counters from morning to evening. The guest must be up; trials and the rehearsal with NACHLAUF=1 (accounts NACH.*) and USER = SPTEST.
# day.sh morning LAST TODAY USER [names]   (YYMMDD) the savings accounts of USER to tape, then the accounts for the counters (kmorg); names: also the names of the savers, after a month-end
# day.sh accounts DIR                      what the counters got, by tape and not on paper (until 4 June 1976 it was 1,626 pages every morning), for the comparison with the books
# day.sh play DIR N SECONDS SEED DAY       N imitated terminals (load.py) from opening to closing, then the second calculation
# day.sh evening DAY N USER                the counters are closed: the journal becomes orders for evening N of the week (current accounts) and cards in USER's reader (savings)
# day.sh savings DIR USER                  trial: the savings evening with DIR/savings.deck and the counters' cards (evening_check.py), every account punched at the end
cd "$(dirname "$0")/../.." || exit 1; export S=${S:-$PWD/system/work/mvt-run}; B=./system/bankctl; G=system/mvt/guest; . $G/tk.sh; TAPE=kasse-morgen.het
job() { local t=$1; shift; if [ $t != - ]; then $B console "devinit 481 tapes/$t${RING- ro}" > /dev/null; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1 > /dev/null
    (for i in $(seq 120); do sleep .4; tmux capture-pane -p -t mvs | grep -q "IEF233A" && { sleep .4; $B console "devinit 481 tapes/$t${RING- ro}" > /dev/null; break; }; done) & fi
  python3 system/kasse/jobs.py "$@" > $S/$1.jcl || return 1; NOLIST=1 KEEP=1 MAX=${MAX:-120} bash $G/sub.sh $1 > $S/$1.out
  [ $t = - ] || { kill %1 2>/dev/null; k mvs 'v 581,offline' 1 1 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B console 'devinit 481 *' > /dev/null; }
  bash $G/lst.sh $S/$1.txt > /dev/null; grep -a "ABEND\|^\*\*\* \|^[A-Z][A-Z .-]* *[0-9][0-9.,]*\|NOT RUN" $S/$1.txt | grep -v "^//\|^IE[FB]\|^HASP\|JOB NAME" | cut -c1-110 | head -25; local n; n=$(grep -a "STEP: " $S/$1.out | sort -u | tee $S/$1.rc | grep -vc 'RC=000[04]')
  ! grep -a "IEF272I\|IEF452I\|IEF257I" $S/$1.txt | cut -c1-100 | grep . && [ -s $S/$1.rc ] && [ "$n" = 0 ] || { echo "$1 DID NOT END WELL"; cut -c1-90 $S/$1.rc; return 1; }; }
case $1 in
morning) f=system/work/tapes/$TAPE; rm -f $f; hetinit -n -d $f > /dev/null 2>&1; { echo ':READ KASSEAUS EXEC A1'; cat system/savings/kasseaus.exec; } > $S/kasseaus.deck; u=${4,,}
  $B console "/purge $u rdr all" > /dev/null; $B read $S/kasseaus.deck $4 > /dev/null; link=(); [ -z "$5" ] || link=("cp link schalter 191 292 rr $(awk '$(NF-1)=="READ"{print $NF}' system/work/vm-passwords | head -1)" 'access 292 b')
  PRE="$B console '/attach 482 to $u as 181' > /dev/null; $B console 'devinit 482 tapes/$TAPE' > /dev/null" timeout ${LIM:-300} bash system/savings/logon.sh $4 'readcard *' "${link[@]}" "kasseaus${5:+ namen}" 'cp detach 181' > $S/kasseaus.out; $B console 'devinit 482 *' > /dev/null
  sed -i '/link schalter/d' $S/kasseaus.out; grep -q 'SPARKONTEN AUF BAND' $S/kasseaus.out || { echo 'no tape with the savings accounts'; tail -20 $S/kasseaus.out; exit 1; }
  if [ -n "$5" ]; then job $TAPE knam || exit 1; fi; job $TAPE kmorg $2 $3 || exit 1; rm -f $f;;
play) D=$2; rm -f $D/told.jsonl; (timeout $(($4 + 200)) python3 system/kasse/load.py run $D $3 $4 ${PACE:-0.02} $5 1 > $D/run.out 2>&1 &); sleep 2; LIVE=live timeout 60 bash system/kasse/test.sh open $D $3 $6 || exit 1
  while pgrep -f "load.py run $D" > /dev/null; do sleep 1; done; tail -3 $D/run.out | cut -c1-300; bash $0 close $D $3;;
close) D=$2; timeout 40 python3 system/kasse/load.py stop $D $3; sleep 4; bash $G/lst.sh $S/kasse.txt > /dev/null; grep -a "^KASSE \|^AUSKU\|^BUCHUNGEN\|^ABGEL\|^SPERREN\|ABEND\|^DATEI" $S/kasse.txt; timeout 200 bash system/kasse/test.sh list $D | tail -8;;
accounts) f=system/work/tapes/kasse-probe.het; rm -f $f; hetinit -n -d $f > /dev/null 2>&1; RING= job kasse-probe.het kprob > $S/kprob.log || { cat $S/kprob.log >&2; exit 1; }; hetget -n $f $S/konten.ebc 1 FB 80 8000 > /dev/null 2>&1 && python3 -c "
import sys; b = open(sys.argv[1], 'rb').read(); print(*(b[i:i + 80].decode('cp037') for i in range(0, len(b), 80)), sep='\n')" $S/konten.ebc > $S/kprob.konten && python3 system/kasse/desk.py opening $2 $S/kprob.konten; r=$?; rm -f $f $S/konten.ebc $S/kprob.konten; exit $r;;
evening) half=$(python3 -c "import sys; d=sys.argv[1]; m=int(d[2:4])+5; print(f'{(int(d[:2])+m//12)%100:02d}{m%12+1:02d}{d[4:]}')" $2); u=${4,,}      # a check stopped today is stopped for half a year
  cp_() { tmux send-keys -t mvs C-c; sleep .3; tmux send-keys -t mvs C-a 1; sleep .8; k mvs "$1" 1 > /dev/null; k mvs begin 1 > /dev/null; }
  $B console "/purge $u rdr all" > /dev/null; cp_ "spool 00d to $u class a nocont"; job - kabend $2 $half $3; r=$?; cp_ 'spool 00d nocont close'; $B console "/query rdr $u all" | tail -1 | cut -c1-90; exit $r;;
savings) D=$2; u=${3,,}; { cat $D/savings.deck; for f in tagpruef.cobol pruefen.exec; do echo ":READ ${f/./ } A1" | tr a-z A-Z; cat system/savings/$f; done; } > $S/savings.deck; : > system/work/cards/STANZER1.punched
  F=$($B console "/query rdr $u all" | sed -n 's/.*MVS  *\([0-9]\{4\}\) .*PUN.*/\1/p' | tail -1); N=$($B read $S/savings.deck $3 | sed -n "s/.*INPUT FOR $3 *FILE *= *0*\([0-9]*\).*/\1/p"); [ -n "$F" ] && [ -n "$N" ] || { echo "cards missing: counters $F, branches $N"; exit 1; }
  timeout ${LIM:-600} bash system/savings/logon.sh $3 "cp order rdr $F" 'readcard *' "cp order rdr $N" 'readcard *' 'erase rest daten a' 'pruefen kasse' taglauf 'cp spool 00d off class p' 'punch sparalt daten a (noheader' 'cp close 00d' > $D/savings.out; sleep 4
  python3 system/kasse/evening_check.py savings $D system/work/cards/STANZER1.punched;;
esac
