#!/bin/sh
# Prove that period COBOL compiles and runs under VM/370. Expected total: 207607.40
cd "$(dirname "$0")"
{ echo "USERID CMSUSER"; echo ":READ ZINSTEST COBOL A1"; cat zinstest.cobol; } > /tmp/zinstest.$$
OUT=$(../vm/run.sh zinstest.session /tmp/zinstest.$$); rm -f /tmp/zinstest.$$
echo "$OUT" | sed -n '/cobol zinstest/,$p' | grep -v '^ *$'
echo "$OUT" | grep -q '207607.40' && echo PASSED || { echo FAILED; exit 1; }
