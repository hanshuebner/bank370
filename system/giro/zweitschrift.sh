#!/bin/bash
# A second copy from the archive: zweitschrift.sh ACCOUNT YYYY-MM-DD YYYY-MM-DD REQUEST-NUMBER. The guest must be up. The listing goes to $S/qzwei.txt and to DRUCK3.
# Takes the tapes with statements from the first day to three weeks and more after the last one: a private customer's postings are printed up to a month later.
cd "$(dirname "$0")/../.." || exit 1; B=./system/bankctl; G_=system/mvt/guest; export S=${S:-$PWD/system/work/mvt-run}; mkdir -p $S; . $G_/tk.sh
V=($(python3 - "$2" "$3" <<'P'
import csv, re, sys, datetime as dt
a, b = sys.argv[1], str(dt.date.fromisoformat(sys.argv[2]) + dt.timedelta(33)); t = []
for r in csv.DictReader(open('sim/tapes/catalogue.csv', encoding='utf-8')):
    m = re.match(r'Statements of the current accounts, (\S+) to ([\d-]+)', r['contents'])
    if m and m[2] >= a and m[1] <= b: t.append((m[1], r['volume']))
print(*(v for _, v in sorted(t)))
P
)); [ ${#V[@]} -gt 0 ] || { echo "no archive tape for this time"; exit 1; }
short(){ echo ${1:2:2}${1:5:2}${1:8:2}; }; today=$(python3 -c "import json; d=json.load(open('sim/clock.json'))['date']; print(d[8:]+'.'+d[5:7]+'.'+d[2:4])")
python3 system/giro/jobs.py qzwei "$1$(short $2)$(short $3)$(printf %-8s "$4")$today" ${V[@]} > $S/qzwei.jcl || exit 1
place(){ python3 - "$1" "$2" <<'P'
import csv, sys, os
f = 'sim/tapes/catalogue.csv'; R = list(csv.DictReader(open(f, encoding='utf-8'))); [r.update(location=sys.argv[2]) for r in R if r['volume'] in sys.argv[1].split()]
with open(f + '.new', 'w', newline='', encoding='utf-8') as o: w = csv.DictWriter(o, R[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(R)
os.rename(f + '.new', f)
P
}
place "${V[*]}" 'Machine room'; $B tape mount BAND2 ${V[0]} > /dev/null || exit 1; $B console '/attach 481 to mvs as 581' > /dev/null; k mvs 'v 581,online' 1 1.5 > /dev/null
# the operator: whatever volume OS/360 asks for on 581 is put on
(done_=; for i in $(seq 600); do sleep .4; v=$(tmux capture-pane -p -t mvs | grep -o 'IE[CF][0-9]*A M 581,B[0-9]*' | tail -1 | grep -o 'B[0-9]*$'); [ -n "$v" ] && [ "$v" != "$done_" ] && { sleep .4; $B console "devinit 481 tapes/$v.het noring" > /dev/null; done_=$v; }; [ -f $S/qzwei.end ] && break; done) &
rm -f $S/qzwei.end; NOLIST=1 KEEP=1 MAX=200 bash $G_/sub.sh qzwei > $S/qzwei.out; touch $S/qzwei.end; wait; bash $G_/lst.sh $S/qzwei.txt > /dev/null
k mvs 'v 581,offline' 1 1.5 > /dev/null; $B console '/detach 481 from mvs' > /dev/null; $B tape unmount BAND2 > /dev/null; place "${V[*]}" 'Bahnhofstraße vault'
echo "tapes ${V[*]}"; grep -a "^ZEILEN GELESEN\|^AUSZUEGE GEDR\|^ZEILEN GEDR\|^LUECKEN\|^\*\*\* [BVA]" $S/qzwei.txt; grep -aq '^LUECKEN *0' $S/qzwei.txt
