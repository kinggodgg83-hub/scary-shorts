#!/bin/bash
# Usage: finish.sh <out.mp4>. Run in the workdir after part0.mp4..partN.mp4 and mix.wav exist.
set -e
ls part*.mp4 | sort -V | sed 's/^/file /' > l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 6M -maxrate 9M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1.5 -ar 48000 -movflags +faststart "$1"
ffprobe -v error -show_entries format=duration,size -of csv "$1"
