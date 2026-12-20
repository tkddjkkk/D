#!/bin/bash
# 사용법:
#  줄별 파일:  ./sync_voice.sh voice/1.wav voice/2.wav ... voice/6.wav
#  한 파일:    ./sync_voice.sh voice/full.wav
# 줄별 파일이면 장면 길이를 각 대사 길이에 맞춰 다시 렌더링하고, 한 파일이면 30초 영상에 그대로 입힘
set -e
cd "$(dirname "$0")"
if [ "$#" -eq 6 ]; then
  T="0"; acc=0; inputs=""; i=0
  for f in "$@"; do
    d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
    seg=$(python3 -c "print(round(max($d+0.45,2.5),2))")
    acc=$(python3 -c "print(round($acc+$seg,2))"); T="$T,$acc"
    ffmpeg -y -loglevel error -i "$f" -af "apad=whole_dur=$seg" -t $seg -ar 48000 -ac 2 "/tmp/seg$i.wav"; inputs="$inputs -i /tmp/seg$i.wav"; i=$((i+1))
  done
  echo "scene times: $T"
  ffmpeg -y -loglevel error $inputs -filter_complex "concat=n=6:v=0:a=1" /tmp/voice_full.wav
  node render.js video_silent_sync.mp4 "$T"
  V=video_silent_sync.mp4
else
  ffmpeg -y -loglevel error -i "$1" -ar 48000 -ac 2 /tmp/voice_full.wav; V=video_silent.mp4
fi
ffmpeg -y -loglevel error -i $V -i /tmp/voice_full.wav -c:v copy -c:a aac -b:a 192k -shortest ../pukey-goddess-shot-trick-reel.mp4
echo "완성: reels/pukey-goddess-shot-trick-reel.mp4"
