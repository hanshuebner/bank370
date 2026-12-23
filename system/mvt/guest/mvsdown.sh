# mvsdown.sh: log the guest off when all jobs have ended, take its packs off the drives, give the terminals back
cd "$(dirname "$0")/../../.." || exit 1; B=./system/bankctl
$B console "/force mvs" | grep -o 'LOGOFF AS MVS'; tmux kill-session -t mvs 2>/dev/null; tmux kill-session -t con 2>/dev/null
for x in 250 251 252 254 255 256 257 230 154 155 156 157; do $B console "/vary offline $x" >/dev/null; done; $B console 'devinit 480 *' >/dev/null; $B console '/enable 1cb' | tail -1
