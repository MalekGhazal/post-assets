#!/bin/bash
set -e; R=$1; D=$2; O=$3; W=w_$R; mkdir -p $W; N=$((D*30)); M=$((N/2)); export PAGE=$R.html
python3 audio_week.py $R $D; ffmpeg -v error -y -i audio.wav -af alimiter=limit=0.76:level=disabled:attack=2:release=40 -ar 48000 $W/a.wav
node render2.mjs 0 $M $W/p1.mp4 & A=$!; node render2.mjs $M $N $W/p2.mp4 & B=$!; wait $A; wait $B
printf "file p1.mp4\nfile p2.mp4\n" > $W/l.txt
ffmpeg -v error -y -f concat -i $W/l.txt -i $W/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t $D -movflags +faststart $O
echo $O $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O)
