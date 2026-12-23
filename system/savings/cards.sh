#!/bin/bash
# The punched cards of a month of savings evenings to one tape of the library, kept ten years (decision 63): cards.sh YYYY-MM DIRECTORY. One file an evening, the cards as they were posted
# (the corrected packs, *-gut.deck, where there are any). Read back and compared. No drive of the machine is needed: the document reader's tape unit writes it.
cd "$(dirname "$0")/../.." || exit 1; M=$1; D=$2; B=./system/bankctl; W=$(mktemp -d); trap 'rm -rf $W' EXIT; F=()
for f in $D/$M-??.deck; do g=${f%.deck}-gut.deck; [ -f $g ] || g=$f; F+=("$g"); done; [ ${#F[@]} -gt 0 ] || { echo "no cards in $D"; exit 1; }
last=$(basename ${f%.deck}); python3 system/giro/tape.py $W/t.aws "${F[@]}" && V=$($B tape free $last) && [ -n "$V" ] || exit 1
hetupd $W/t.aws system/work/tapes/$V.het > /dev/null 2>&1 || exit 1; i=0
for f in "${F[@]}"; do i=$((i + 1)); hetget -n system/work/tapes/$V.het $W/f $i U 0 8000 > /dev/null 2>&1; python3 - "$f" $W/f <<'P' || { echo "tape $V is not good: $f"; exit 1; }
import sys
want = b''.join(f'{l:80}'.encode('cp037') for l in open(sys.argv[1]).read().splitlines()); sys.exit(want != open(sys.argv[2], 'rb').read())
P
done
$B tape note $V "Savings cards of $M, $i evenings" "$(( ${M:0:4} + 10 ))-12-31" 'Bahnhofstraße vault' && flock system/work/tapes.lock sed -i "s/^$V,[0-9-]*,/$V,$last,/" sim/tapes/catalogue.csv
echo "tape $V: savings cards of $M, $i evenings, read back and compared"
