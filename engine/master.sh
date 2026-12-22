#!/bin/sh
# Master with the ffmpeg this machine has (6.x): two-pass loudnorm to -14 LUFS / -1.5 dBTP on the WAV alone,
# trim or pad the audio to the picture's length, then mux (picture copied, AAC 192k). With ffmpeg 7+ use core/render/mux.sh instead.
#   sh master.sh video.mp4 mix.wav out.mp4
set -e
V=$1; A=$2; O=$3; T=$(mktemp -d)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
J=$(ffmpeg -hide_banner -nostats -i "$A" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$J" | sed -n "s/.*\"$1\" : \"\([^\"]*\)\".*/\1/p"; }
ffmpeg -v error -y -i "$A" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,alimiter=limit=0.84:level=false,apad" -t "$DUR" -ar 48000 "$T/norm.wav"
ffmpeg -v error -y -i "$V" -i "$T/norm.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$O"
ffmpeg -hide_banner -nostats -i "$O" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' '
rm -rf "$T"
