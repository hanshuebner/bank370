#!/bin/bash
# The savings evening under OS/360, beside the one under CMS (decision 84). The guest must be up, nothing else running. Accounts in own data sets SPAR.*; those of user SPAREN are only read.
# mvs.sh tape FILE           FILE = SPARALT (now) or SPARVOR (before the last evening) of SPAREN to the tape system/work/tapes/spar-mvs.het
# mvs.sh job ARGUMENTS       one job of mvs.py; slad and svgl read that tape (TAPE=NAME: another one in system/work/tapes, e.g. of mvs_expect.py)
# mvs.sh week P DAY...       the evenings DAY... (cards in P, from parallel.py) as one deck; every new total against P/plan.csv. LISTS=DAY: that day with the lists for the branches; JOURNAL=KASSE.SPARK1: a day at the terminals, right after its evening (kabend)
cd "$(dirname "$0")/../.." || exit 1; export S=${S:?}; B=./system/bankctl; G=system/mvt/guest; . $G/tk.sh; TAPE=${TAPE:-spar-mvs.het}; T=system/work/tapes/$TAPE
listing() { bash $G/lst.sh $S/$1.txt > /dev/null; grep -a "ABEND [SU][0-9]\|COMPLETION CODE\|^\*\*\* " $S/$1.txt | grep -v '^//\|^HASP' | cut -c1-110 | sort -u | head; grep -a "IEF272I\|IEF452I" $S/$1.txt | cut -c1-90; grep "STEP: " $S/$1.out | sort -u | grep -v 'RC=000[04]' | cut -c1-90; grep -q "STEP: " $S/$1.out || echo "$1: no step ran"; }
case $1 in
tape) rm -f $T; hetinit -n -d $T > /dev/null 2>&1; { echo ':READ SPARAUS EXEC A1'; cat system/savings/sparaus.exec; } > $S/sparaus.deck
  # class A of SPAREN's reader only: the totals for the ledger wait in class S
  N=$($B read $S/sparaus.deck SPAREN | sed -n 's/.*INPUT FOR SPAREN *FILE *= *0*\([0-9]*\).*/\1/p'); [ -n "$N" ] || { echo 'the deck did not arrive'; exit 1; }
  PRE="$B console '/attach 482 to sparen as 181' > /dev/null; $B console 'devinit 482 tapes/$TAPE' > /dev/null" timeout 300 bash system/savings/logon.sh SPAREN "cp order rdr $N" 'readcard *' "sparaus ${2^^}" 'cp detach 181' > $S/sparaus.out
  $B console 'devinit 482 *' > /dev/null; grep -q 'AUF BAND' $S/sparaus.out && echo "${2^^} on tape" || { tail -20 $S/sparaus.out; exit 1; };;
job) J=$2; shift; python3 system/savings/mvs.py "$@" > $S/$J.jcl || exit 1; [[ $J != slad && $J != svgl ]] || { $B console "devinit 481 tapes/$TAPE ro" > /dev/null; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1 > /dev/null
    (for i in $(seq 120); do sleep .4; tmux capture-pane -p -t mvs | grep -q "IEF233A" && { sleep .4; $B console "devinit 481 tapes/$TAPE ro" > /dev/null; break; }; done) & W=$!; }
  NOLIST=1 KEEP=1 MAX=${MAX:-300} bash $G/sub.sh $J > $S/$J.out
  [ -z "$W" ] || { kill $W 2>/dev/null; k mvs 'v 581,offline' 1 1 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B console 'devinit 481 *' > /dev/null; }
  listing $J; echo "$J ended";;
week) P=$2; shift 2; J=(); i=0; for d in "$@"; do i=$((i + 1)); python3 system/savings/mvs.py stag $i $P $d "$([ "$LISTS" = $d ] && echo x)" $JOURNAL > $S/stag$i.jcl || exit 1; J+=(stag$i); done
  NOLIST=1 KEEP=1 MAX=${MAX:-600} bash $G/sub.sh "${J[@]}" > $S/stag1.out; listing stag1
  python3 - $S/stag1.txt $P/plan.csv "$@" <<'PY';;
import csv, re, sys
text = open(sys.argv[1], encoding='latin-1').read(); got = [int(re.sub(r'\D', '', m)) for m in re.findall(r'NEUER BESTAND .* ([\d.]+,\d\d)', text)]; valid = len(re.findall(r'^.?NEUE GENERATION, KONTEN', text, re.M)); want = {r['date']: int(r['machine_pf']) for r in csv.DictReader(open(sys.argv[2]))}; days = sys.argv[3:]
bad = [d for i, d in enumerate(days) if i >= len(got) or got[i] != want[d]]; print(len(days), 'evenings under OS/360,', len(bad), 'different', *bad); valid == len(days) or print('ONLY', valid, 'BECAME VALID'); sys.exit(bool(bad) or not len(got) == valid == len(days))
PY
esac
