#!/bin/bash
# side.sh YYYY-MM DIR [FROM [TO]]: the savings evenings of a month a second time under OS/360 (decision 89), after month.sh with STAY=1 (guest up, SPAREN at the end of the month). DIR from parallel.py. FROM: the days before are posted already (kasse/week.sh, days at the terminals). TO: only up to there, the comparison waits for the last part.
# One deck a week, every total against the plan, the last evening with the lists for the branches; then every account against SPAREN, and a tape. Ends with "side-done" or "side-done WRONG".
cd "$(dirname "$0")/../.." || exit 1; export S=${S:?}; M=$1; P=$2; X=system/savings/mvs.sh; t() { echo "$(date +%T) $*"; }; stop_() { t "$*"; t side-done WRONG; exit 1; }
mapfile -t D < <(cut -d, -f1 "$P/plan.csv" | grep "^$M" | awk -v f="$3" -v t="${4:-9}" '$0 >= f && $0 <= t'); LAST=$(tail -1 "$P/plan.csv" | cut -d, -f1); W=(); old=
run() { [ ${#W[@]} = 0 ] || { t "week to ${W[-1]}"; LISTS=$LAST bash $X week "$P" "${W[@]}" || stop_ "week to ${W[-1]}"; }; W=(); }
for d in "${D[@]}"; do w=$(date -d "$d" +%G%V); [ "$w" = "$old" ] || run; old=$w; W+=("$d"); done; run; [ -z "$4" ] || [ "$4" = "$LAST" ] || { t side-done; exit 0; }
t accounts; bash $X tape SPARALT || stop_ tape; bash $X job svgl
n=$(sed -n 's/.*RECORDS COMPARED = 0*\([0-9]*\).*/\1/p' $S/svgl.txt | head -1); ! grep -aq 'IEB2[0-9]*I.*\(NOT EQUAL\|UNEQUAL\|EXTRA\)' $S/svgl.txt && [ "${n:-0}" -gt 50000 ] && grep -q 'VERGL .*RC=0000' $S/svgl.out || stop_ 'accounts different or not compared'
t "$n accounts equal"; bash system/giro/save.sh savings "$LAST" | tail -1; t side-done
