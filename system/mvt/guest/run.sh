: ${S:=$PWD/system/work/mvt-run}; mkdir -p $S; G_=system/mvt/guest
g(){ grep -a 'ANDERS\|KONTEN \|GEBUCHT\|HALBE\|ABSICHT\|PASST NICHT\|ABEND\|IKF111' $S/list.txt | awk '!x[$0]++' | cut -c1-120 | tail -${G:-9}; }
run(){ python3 system/mvt/jobs.py "$@" > $S/$1.jcl; S=$S KEEP=1 MAX=${W:-14} LINES_=${L:-1} bash $G_/sub.sh $1 | grep -v list.txt; g; echo =====; }
