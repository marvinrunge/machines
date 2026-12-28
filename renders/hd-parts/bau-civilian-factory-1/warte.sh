# warte.sh <log> <pattern>: waits up to 170 s until the pattern stands in the log, then shows its lines
cd C:/Projekte/machines/renders/hd-parts
for i in $(seq 32); do grep -q "$2" $1 2>/dev/null && break; sleep 5; done
grep -v "baked\|zutaten\|stray\|RESULT lack\|RESULT shot" $1 2>/dev/null | tail -${3:-14} | cut -c1-210
