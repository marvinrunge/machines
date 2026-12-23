#!/bin/bash
# waits up to 170 s for any of the picture batches to end
timeout 170 bash -c 'until [ $(cat log/st-bild1.txt log/st-bild2.txt log/st-gang.txt 2>/dev/null | grep -c ENDE) -ge '$1' ]; do sleep 5; done'; grep -l ENDE log/st-*.txt | tr '\n' ' '
