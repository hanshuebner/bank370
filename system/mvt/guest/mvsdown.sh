# mvsdown.sh: log the guest off when all jobs have ended, give the terminals back
cd "$(dirname "$0")/../../.." || exit 1; B=./system/bankctl
$B console "/force mvs" | grep -o 'LOGOFF AS MVS'; tmux kill-session -t mvs 2>/dev/null; tmux kill-session -t con 2>/dev/null
sleep 4      # The packs stay on their drives: CP failed twice (PRG001: 31 July 1975 and 31 March 1976) while they were varied offline after the forced logoff; the wait did not help
$B console 'devinit 480 *' >/dev/null; $B console '/enable 1cb' | tail -1
$B console '/query time' | grep -q 'TIME IS' || { echo 'VM DOES NOT ANSWER: systemctl restart bank370'; exit 1; }
