#!/bin/bash
# After tools/month.py: let the machine live to the new date, then load the balances of the last month-end into the
# counter screen (user SCHALTER), the administration (user VERWALT) and the demonstration (user CMSUSER). Uses the terminal SYSPROG.
# If it stops halfway, run it again. It waits up to 20 minutes for people at the terminals and throws nobody out.
cd "$(dirname "$0")/.." || exit 1
D=$(mktemp -d); trap 'rm -rf "$D"; tmux kill-session -t monthend 2>/dev/null' EXIT; B=./system/bankctl; T=monthend
OLD=$(python3 -c "import json,datetime as d; x=d.date.fromisoformat(json.load(open('sim/clock.json'))['date']); y,m=x.year-1,x.month-1; print(f'{y%100-(m<1):02d}{m or 12:02d}')")   # the inquiry record is kept for a year
pw(){ awk -v k="$1" '$1==k{print $2}' system/work/vm-passwords; }
key(){ tmux send-keys -t $T "$@"; }; shows(){ tmux capture-pane -p -t $T | grep -q "$1"; }
free(){ for i in $(seq 240); do $B status | grep -q "in use" || return 0; sleep 5; done; echo "Somebody is still at a terminal."; exit 1; }
deck(){ [ -n "$H" ] || $B console "/purge $(echo $2 | tr A-Z a-z) rdr all" >/dev/null; $B read "$1" "$2" | sed -n "s/.*INPUT FOR $2 *FILE *= *0*\([0-9]*\).*/\1/p"; }
await(){ for i in $(seq 10); do shows 'CP READ' && return; key Enter; sleep 1; done; echo "No terminal"; exit 1; }
cms(){ for c in "$@"; do [ "$c" = BAND ] && { $B console '/attach 481 to schalter as 181' > /dev/null; sleep 1.5; continue; }; key C-c; sleep .3; key -l "$c"; key Enter
  for i in $(seq 200); do sleep .25; shows 'MORE\.\.\.\|HOLDING' && { key C-c; sleep .3; continue; }
    tmux capture-pane -p -t $T | grep -v '^ *$' | tail -4 | grep -q '^ *Ready' && break; done
  tmux capture-pane -p -t $T | grep -E '^ *Ready\(|DMS[A-Z]+[0-9]+[EST]' && { echo "Failed: ${c%% *}"; exit 1; }; done; true; }
off(){ key C-c; sleep .3; key 'cp logoff' Enter; sleep 2; }
$B staff home; python3 tools/check.py | tail -1
python3 system/counter-screen/deck.py data > "$D/counter" && python3 system/counter-screen/deck.py admin data > "$D/admin" && python3 system/demo/deck.py > "$D/demo" || exit 1
free; $B advance || exit 1
$B console '/purge maint rdr class m' > /dev/null      # one measurement file a day; they once filled the spool space
free; tmux kill-session -t $T 2>/dev/null; tmux new-session -d -s $T -x 90 -y 30 "$B terminal SYSPROG"; sleep 1; await
load(){ # USER DECK COMMAND...: its program stands still while the new files come in
  local U=$1 u=$(echo $1 | tr A-Z a-z); $B console "/force $u" > /dev/null; N=$(deck "$2" $U); [ -n "$N" ] || { echo "The deck did not arrive."; exit 1; }; shift 2
  key "logon $u $(pw $U) noipl" Enter; sleep 1.5; key 'ipl cms' Enter; sleep 1.5; key 'access (noprof' Enter; sleep 1.2; cms "cp order rdr $N" 'readcard *' "$@"; }
# balances of the current accounts from OS/360 (system/giro/handover.sh), when they wait in SCHALTER's reader; from October 1975 every month
H=$($B console '/query rdr schalter all' | sed -n 's/.*MVS  *\([0-9]\{4\}\) .*PUN.*/\1/p' | tail -1); R=("bericht $OLD")
if [ -n "$H" ]; then for x in cobol exec; do echo ":READ SALDEN ${x^^} A1"; cat system/counter-screen/salden.$x; done >> "$D/counter"; R=('cobol salden' "cp order rdr $H" 'readcard *' "salden $OLD"); fi
# their last movements from OS/360 (save.sh counter), when the tape is from the month that just ended
if grep -q "^B00100,$(date -d "$(python3 -c "import json; print(json.load(open('sim/clock.json'))['date'])") - 1 month" +%Y-%m)" sim/tapes/catalogue.csv; then
  for x in umsatz.exec umslad.cobol; do echo ":READ ${x/./ } A1" | tr a-z A-Z; cat system/counter-screen/$x; done >> "$D/counter"; $B tape mount BAND2 B00100 || exit 1; R+=('cobol umslad' BAND umsatz); BAND=1; fi
load SCHALTER "$D/counter" "${R[@]}"; [ -n "$H" ] && tmux capture-pane -p -t $T | grep 'SALDEN\|KARTE\|\*\*\*'; [ -z "$BAND" ] || shows 'UMSAETZE UEBERNOMMEN' || { echo "The last movements did not arrive at the counter."; exit 1; }; [ -z "$BAND" ] || cms 'cp detach 181'; H= && echo "Reports for the departments made."; off; [ -z "$BAND" ] || $B tape unmount BAND2; await
load VERWALT "$D/admin"; off; await
key "logon maint $(pw MAINT)" Enter; sleep 2.5; key C-c; sleep .5; key Enter; sleep 1; key C-c; sleep .5
cms "cp autolog schalter $(pw SCHALTER)" 'cp query schalter'; shows 'SCHALTER - DSC' && echo "Counter screen loaded and running."
$B places
cms "cp autolog verwalt $(pw VERWALT)" 'cp query verwalt'; shows 'VERWALT  - DSC' && echo "Administration loaded and running."; off; await
N=$(deck "$D/demo" CMSUSER); key "logon cmsuser $(pw CMSUSER)" Enter; sleep 2.5; key C-c; sleep .5; key Enter; sleep 1; key C-c; sleep .5
cms "cp order rdr $N" 'readcard *' 'cobol konto' && echo "Demonstration loaded."; off
