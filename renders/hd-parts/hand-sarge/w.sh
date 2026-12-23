# w.sh <log>   waits up to 170 s for ENDE
cd /c/Projekte/machines/renders/hd-parts; for i in $(seq 34); do grep -q ENDE hand-sarge/log/$1 2>/dev/null && break; sleep 5; done; date +%H:%M; cut -c1-260 hand-sarge/log/$1 2>/dev/null; df -h /c | tail -1 | awk '{print $4}'
