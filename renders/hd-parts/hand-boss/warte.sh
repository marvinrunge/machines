# until the run that writes log/lauf.txt has ended or stopped, at most 170 s
L=/c/Projekte/machines/renders/hd-parts/hand-boss/log; sleep 4; for i in $(seq 1 33); do grep -q "ENDE\|FAILED\|stopped" $L/lauf.txt && break; sleep 5; done
grep -v "HIP\|RESULT weit\|RESULT lack" $L/lauf.txt | tail -${1:-3} | cut -c1-140; ls -t $L | head -2
