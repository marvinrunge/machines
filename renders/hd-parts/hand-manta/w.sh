#!/bin/bash
# w.sh <file> <words> <newer than>   waits up to 170 s for a line in a file
timeout 170 bash -c "until grep -aq \"$2\" $1 2>/dev/null && [ $1 -nt $3 ]; do sleep 5; done" && echo da || echo noch nicht
