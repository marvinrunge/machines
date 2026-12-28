# warte.sh <log> : until the run that writes there has ended (last line "ENDE")
for i in $(seq 1 580); do grep -q "^ENDE" "$1" 2>/dev/null && break; sleep 1; done; cut -c1-230 "$1"
