#!/bin/sh
# Prove that DOS/VS starts as a guest under VM/370 and runs a job.
cd "$(dirname "$0")"
OUT=$(../vm/run.sh dosvs-guest.session dosvs-guest.deck)
echo "$OUT" | sed -n '/cp ipl 150/,$p' | grep -v '^ *$'
echo "$OUT" | grep -q 'EOJ GAST' && ! echo "$OUT" | grep -q CANCELED && echo PASSED || { echo FAILED; exit 1; }
