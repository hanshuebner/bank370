#!/bin/sh
# Check digits on the machine: 500 real new numbers, 5 with a wrong digit, 5 with two digits swapped.
cd "$(dirname "$0")"; D=$(mktemp)
{ echo "USERID CMSUSER"; echo ":READ PRUEFZ COBOL A1"; cat pruefz.cobol; echo ":READ NUMMERN DATEN A1"
python3 - <<'P'
import csv
n = [r['new_number'] for r in csv.DictReader(open('../../sim/bank/new-numbers.csv'))]
good = n[::len(n) // 500][:500]
bad = [x[:3] + str((int(x[3]) + 4) % 10) + x[4:] for x in good[:5]]
bad += [x[:5] + x[6] + x[5] + x[7] for x in good if x[5] != x[6]][:5]
print('\n'.join(good + bad))
P
} > "$D"
OUT=$(../vm/run.sh pruefz.session "$D"); rm -f "$D"
echo "$OUT" | sed -n '/cobol pruefz/,$p' | grep -v '^ *$'
echo "$OUT" | grep -q 'RICHTIG *500' && echo "$OUT" | grep -q 'FEHLER *10' && echo PASSED || { echo FAILED; exit 1; }
