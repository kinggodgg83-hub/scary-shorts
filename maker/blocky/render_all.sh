#!/bin/bash
# Renders in 24 chunks, 4 at a time, skipping finished ones. Run it again until it prints "all done".
n=24; seq 0 $((n-1)) | xargs -P 4 -I{} bash -c "[ -f part{}.mp4 ] || python3 render.py r {} $n"
[ "$(ls part*.mp4 | wc -l)" = $n ] && echo all done
