#!/bin/bash
# The parallel run on the bank's machine: parallel.sh YYYY-MM DIRECTORY [FIRST-DAY [LAST-DAY]]
# DIRECTORY comes from parallel.py. Every evening at 18:00: read the day's cards, TAGLAUF (posting, branch lists), compare the new total with the
# expected one. On Fridays all of SPAREN's disk goes to tape, kept five weeks; from October 1974, when the machine is in charge, the accounts and the day's
# cards go to tape on every other evening too (kept eight days, the last evening of a month 13 months). After the last evening every account is compared with
# the books of the simulation, and the balance lists for the branches are printed.
# Uses SYSPROG; throws nobody out, waits up to 20 minutes for a free terminal. Stops at the first surprise; to go on, name the next day.
cd "$(dirname "$0")/../.." || exit 1
DRIVE=BAND1; DA=480; [ -z "$TOGETHER" ] || { DRIVE=BAND3; DA=482; }      # TOGETHER=1: the clock already stands at the end of the month and the current accounts run at the same time (system/month.sh); own drive
M=$1; P=$2; FROM=${3:-0}; TO=${4:-9}; B=./system/bankctl; T=parallel; REC=sim/bank/parallel/$M-evenings.csv; PUNCH=system/work/cards/STANZER1.punched
trap 'tmux kill-session -t =$T 2>/dev/null' EXIT; [ -s "$REC" ] || echo "date,cards,refused,paper_pf,machine_pf,difference_pf,tape" > "$REC"
pw(){ awk -v k="$1" 'NF==2&&$1==k{print $2}' system/work/vm-passwords; }
key(){ tmux send-keys -t $T "$@"; }; scr(){ tmux capture-pane -p -t $T | grep -v '^ *$'; }
free(){ [ -z "$TOGETHER" ] || return 0; for i in $(seq 400); do $B status | grep -q "in use" || return 0; sleep 3; done; echo "Somebody is still at a terminal."; exit 1; }
cms(){ for c in "$@"; do key C-c; sleep .3; key -l "$c"; key Enter; local ok=
  for i in $(seq 1800); do sleep .1; X=$(scr); if grep -q 'MORE\.\.\.\|HOLDING' <<< "$X"; then echo "$X"; key C-c; sleep .3; continue; fi
    tail -4 <<< "$X" | grep -q '^ *Ready' && { ok=1; break; }; done
  echo "$X"; [ -n "$ok" ] || { echo "No answer to: $c"; return 1; }; done; }
till(){ for i in $(seq ${2:-80}); do scr | grep -q "$1" && return 0; sleep .1; done; return 1; }        # wait for a text, not for a time
on(){ free; tmux kill-session -t =$T 2>/dev/null; tmux new-session -d -s $T -x 90 -y 30 "$B terminal SYSPROG"
  for i in $(seq 25); do till 'CP READ' 6 && break; key Enter; done
  key "logon sparen $(pw SPAREN) noipl" Enter; till 'LOGON AT\|RECONNECTED' || { scr; echo "No logon."; exit 1; }; sleep .3
  key C-c; sleep .3; key 'cp define storage 12m' Enter; till 'STORAGE =' ; key 'cp ipl cms' Enter; till '^ *VM/370 CMS\|^ *CMS' ; sleep .3; key Enter; till 'Ready' || { scr; echo "CMS does not answer."; exit 1; }; }
off(){ key C-c; sleep .3; key 'cp logoff' Enter; till 'LOGOFF AT' 30; tmux kill-session -t =$T 2>/dev/null; }
deck(){ $B console '/purge sparen rdr all' > /dev/null; local n; n=$(wc -c < system/work/machine.log); $B read "$1" SPAREN > /dev/null
  for i in $(seq 60); do tail -c +$n system/work/machine.log | grep -q 'INPUT FOR SPAREN' && return; sleep .5; done; echo "The deck did not arrive."; exit 1; }
newrate(){ local f r; while IFS=, read -r f r _ <&4; do                # a new rate from the first of this month (sim/bank/savings-rates.csv): before its first evening
    [ "${f:0:7}" = "$M" ] && [ "$1" = "$(sed -n 2p "$P/plan.csv" | cut -d, -f1)" ] || continue; local t=${f:8:2}${f:5:2}
    { echo ':READ NEUSATZ EXEC A1'; cat system/savings/neusatz.exec; echo ':READ TAGLAUF EXEC A1'; cat system/savings/taglauf.exec; echo ':READ SATZNEU COBOL A1'; cat system/savings/satzneu.cobol; echo ':READ AENDER DATEN A1'; printf '%s%04d\n' "$t" "$r"; } > "$P/rate.deck"
    deck "$P/rate.deck"; cms 'readcard *' 'cobol satzneu' "neusatz $t${f:2:2}" > "$P/rate.out"; grep -q 'ZINSSATZ EINGETRAGEN\|SCHON EINGETRAGEN' "$P/rate.out" || { cat "$P/rate.out"; exit 1; }; echo "New rate $r from $f"; done 4< sim/bank/savings-rates.csv; }
# from October 1976: the totals of every evening for the general ledger (system/hauptbuch/). A failure here is told and does not stop the savings: they are posted already
ledger() { local tag="${1//-/}" f aus=$2; tag=${tag:2}; [[ "$1" < 1976-10 ]] && return
  { printf ':READ HTAG DATEN A1\n%s\n' "$tag"; [ -n "$HSPAR" ] || for f in 'hspar cobol' 'hspar exec' 'hauptaus exec' 'hstanz exec'; do set -- $f; echo ":READ ${1^^} ${2^^} A1"; cat system/savings/$1.$2; done; [ -n "$LFIRST" ] || LFIRST=$tag; [ "$aus" != aus ] || python3 system/hauptbuch/jobs.py hkopf $LFIRST $tag; } > "$P/ledger.deck"
  deck "$P/ledger.deck"; if [ -z "$HSPAR" ]; then cms 'readcard *' 'cobol hspar' > "$P/hspar.out"; HSPAR=1; else cms 'readcard *' > /dev/null; fi
  cms "exec hspar $tag" > "$P/$tag.haupt"; grep 'HAUPTBUCH 200' "$P/$tag.haupt" | tail -1 | grep -q "$W3" || echo "$tag: LEDGER totals of the savings missing or wrong"; }
OPEN=; LAST=$(tail -1 "$P/plan.csv" | cut -d, -f1)
while IFS=, read -r d cards refused paper want <&3; do
  [ "$d" = date ] && continue; [[ "$d" < "$FROM" || "$d" > "$TO" ]] && continue
  # WEEKLY=1 (from January 1975, to save our time): the evenings of a week one after another on its last evening, one tape a week
  week=$(date -d "$d" +%G%V); end=$d; [ -z "$WEEKLY" ] || end=$(cut -d, -f1 "$P/plan.csv" | grep '^1' | while read -r x; do [ "$(date -d "$x" +%G%V)" = "$week" ] && [[ ! "$x" > "$TO" ]] && echo "$x"; done | tail -1)
  if [ "$week" != "$OPEN" ] || [ -z "$WEEKLY" ]; then [ -n "$TOGETHER" ] || { python3 -c "import sys; sys.path.insert(0,'tools'); import books; books.set_date('$end')"; free; $B advance 18:00 | tail -1; }; on; OPEN=$week; fi
  newrate "$d"
  KASSE=
  if [ -f "$P/$d.kasse" ]; then      # a day at the counters: their cards (kabend) wait in the reader, first of all into KASSE DATEN
    F=$($B console '/query rdr sparen all' | sed -n 's/.*MVS  *\([0-9]\{4\}\) .*PUN.*/\1/p' | tail -1); [ -n "$F" ] || { echo "$d: the journal of the counters did not come"; exit 1; }
    cms "cp order rdr $F" 'readcard *' > "$P/$d.journal" || exit 1; cms 'erase rest daten a' > /dev/null; KASSE=1; fi
  deck "$P/$d.deck"; : > "$P/$d.pruef"
  if [ -f "$P/$d-gut.deck" ]; then             # packs with head cards: check, put right, check again, and only then post
    cms 'readcard *' pruefen > "$P/$d.pruef" || exit 1; bad=$(grep 'DAVON MIT DIFFERENZ' "$P/$d.pruef" | tail -1 | tr -dc 0-9)
    [ "$bad" = "$refused" ] || { cat "$P/$d.pruef"; echo "$d: $bad branches with a difference, expected $refused"; exit 1; }
    [ "$bad" = 0 ] || { deck "$P/$d-gut.deck"; cms 'readcard *' pruefen >> "$P/$d.pruef" || exit 1; }
    [ -z "$KASSE" ] || { cms 'pruefen kasse' > "$P/$d.pruef2" || exit 1; grep -q 'ES KANN GEBUCHT WERDEN' "$P/$d.pruef2" || { cat "$P/$d.pruef2"; exit 1; }; }
    grep -q 'ES KANN GEBUCHT WERDEN' "$P/$d.pruef" || { cat "$P/$d.pruef"; exit 1; }; wrong=0
    cms taglauf > "$P/$d.out" || { cat "$P/$d.out"; exit 1; }
  else wrong=$refused; cms 'readcard *' taglauf > "$P/$d.out" || { cat "$P/$d.out"; exit 1; }; fi
  pick(){ grep "$1" "$P/$d.out" | tail -1 | tr -d '. ' ; }
  got=$(pick 'NEUER BESTAND' | sed 's/^NEUERBESTAND//'); n=$(pick 'ABGEWIESENE POSTEN' | sed 's/.*POSTEN//; s/0,00$//'); [ -n "$n" ] || n=0
  w=$(printf '%d,%02d' $((want / 100)) $((want % 100))); volume=
  if [[ "$got" != *"$w" ]] || [ "$n" != "$wrong" ] || ! grep -q TAGESLISTE "$P/$d.out"; then echo "$d: machine $got refused $n, expected $w refused $wrong"; tail -30 "$P/$d.out"; exit 1; fi
  W3=$(sed -E ':a;s/^([0-9]+)([0-9]{3})/\1.\2/;ta' <<< "$w"); ledger "$d" $([ "$d" = "$end" ] && echo aus)
  if [ "$d" = "$end" ] && [[ ! "$d" < 1976-10 ]]; then cms 'exec hauptaus' > "$P/hauptaus.out"; grep -q 'SUMMEN AN DAS HAUPTBUCH' "$P/hauptaus.out" || echo "$d: LEDGER totals of the week not handed over"; LFIRST=; fi
  kind=; what="sparalt daten a;letzter daten a"; keep=8; [[ "$d" > 1974-10 ]] && kind='daily copy'
  if [ "$d" != "$end" ]; then kind=; elif [ -n "$WEEKLY" ] || [ "$(date -d "$d" +%u)" = 5 ]; then kind='Friday copy'; what='* * a'; keep=35; fi
  if [ "$d" = "$LAST" ] && [[ "$d" > 1974-10 ]]; then kind='month-end copy'; what='* * a'; keep=396; fi
  if [ -n "$kind" ]; then dumps=(); IFS=';' read -ra W <<< "$what"; for x in "${W[@]}"; do dumps+=("tape dump $x"); done
    volume=$($B tape free "$d"); [ -n "$volume" ] || { echo "$d: no tape"; exit 1; }
    $B tape mount $DRIVE "$volume" ring || exit 1; $B console "/attach $DA to sparen as 181" > /dev/null; sleep 1.5
    cms 'tape rew' "${dumps[@]}" 'tape wtm 2' 'tape rew' 'tape load sparalt daten c' 'compare sparalt daten a sparalt daten c' 'tape rew' 'cp detach 181' > "$P/$d.tape" || exit 1
    grep -q 'COMPARING' "$P/$d.tape" && ! grep -qi 'DMS[A-Z]*[0-9]*[ES]\|do not compare\|not found' "$P/$d.tape" || { cat "$P/$d.tape"; exit 1; }
    $B tape unmount $DRIVE > /dev/null; $B tape note "$volume" "Savings accounts, $kind of $d" "$(date -d "$d + $keep days" +%F)" "Bahnhofstraße vault"
    flock system/work/tapes.lock sed -i "s/^$volume,[0-9-]*,/$volume,$d,/" sim/tapes/catalogue.csv
  fi
  if [ "$d" = "$LAST" ]; then : > $PUNCH; cms 'cp spool 00d off class p nohold nocont' 'punch sparalt daten a (noheader' 'cp close 00d' > /dev/null
    [[ "$d" > 1974-09-27 ]] && { cms bestlist > "$P/bestlist.out" && [[ "$(grep 'ALLE GESCHAEFTSSTELLEN' "$P/bestlist.out" | tail -1 | tr -d '. ')" == *"$w"* ]] || { cat "$P/bestlist.out"; echo "$d: the balance lists do not agree"; exit 1; }; }; fi
  [ "$d" != "$end" ] || off; echo "$d,$cards,$refused,$paper,$want,$((want - paper)),$volume" >> "$REC"; echo "$d: $cards cards, $refused refused, as expected; off the paper books by $((want - paper)) pf ${volume:+, tape $volume}"
  if [ "$d" = "$LAST" ]; then
    for i in $(seq 60); do a=$(wc -l < $PUNCH); sleep 2; [ "$a" -gt 50000 ] && [ "$a" = "$(wc -l < $PUNCH)" ] && break; done
    python3 - "$P/end.bal" $PUNCH <<'PY' || exit 1
import sys
want = {a: int(b) for a, b in (l.split() for l in open(sys.argv[1]))}; got = {}
for l in open(sys.argv[2], encoding='latin-1'):
    l = l.rstrip('\r\n').lstrip('\f')
    if l[:8].isdigit() and len(l) >= 27: s = l[16:27]; c = '{ABCDEFGHI'.find(s[-1]); got[l[:8]] = int(s if c < 0 else s[:-1] + str(c))
bad = [k for k in want if got.get(k) != want[k]] + [k for k in got if got[k] and k not in want]
print(f'Every account compared: {len(want)} open, {sum(want.values()) / 100:.2f} DM in the books, {sum(got.values()) / 100:.2f} on the machine, {len(bad)} different', bad[:5]); sys.exit(bool(bad))
PY
    cp $PUNCH $P/end.punch; python3 system/savings/interest_check.py $M figures "$P/end.punch" || exit 1
    : > $PUNCH
  fi
done 3< "$P/plan.csv"
