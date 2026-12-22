#!/bin/sh
# Run an unattended session from fresh disks: run.sh SESSION [CARD-DECK]
# Session lines are "seconds to wait after|Hercules command"; a leading / types on the VM console.
S=$(realpath "$1"); [ -n "$2" ] && C=$(realpath "$2")
cd "$(dirname "$0")/work/machine" || { echo "run fetch.sh first"; exit 1; }
# DOS/VS disks appear as real devices 730-734, if fetched
if [ -d ../dos ] && ! grep -q '^0730' sixpack.conf; then
  i=0; for v in DOSR34 PWRR34 VSAM01 OPTLB1 WORK01; do echo "073$i 3350 ../dos/$v.cckd ro sf=dos-${v}_1.shadow"; i=$((i+1)); done >> sixpack.conf
fi
rm -f dos-*.shadow disks/shadows/*; cp ../shadows/* disks/shadows/
[ -n "$C" ] && cp "$C" io/deck.txt
awk -F'|' '{w=$1; sub(/^[^|]*\|/,""); print; print "pause " w}' "$S" > hercules.rc; echo quit >> hercules.rc
timeout 90 hercules -d -f sixpack.conf </dev/null 2>&1 | sed -E 's/\x1b\[[0-9;]*[A-Za-z]//g' | grep -v '^HHC'
