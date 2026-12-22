#!/bin/bash
# contact sheet: film/sheet.sh out.jpg cols width img...
o=$1; c=$2; w=$3; shift 3; n=$#; r=$(( (n + c - 1) / c )); a=(); f=""; i=0
for p in "$@"; do a+=(-i "$p"); f+="[$i:v]scale=$w:-2,pad=$w:ih[v$i];"; i=$((i+1)); done
for ((k=0;k<n;k++)); do f+="[v$k]"; done
if [ $n -eq 1 ]; then ffmpeg -loglevel error -y -i "$1" -vf scale=$w:-2 -q:v 3 "$o"; else
l=""; for ((k=0;k<n;k++)); do x=$((k%c)); y=$((k/c)); X=0; for((j=0;j<x;j++)); do X+="+w0"; done; Y=0; for((j=0;j<y;j++)); do Y+="+h0"; done; l+="$X"_"$Y|"; done
ffmpeg -loglevel error -y "${a[@]}" -filter_complex "${f}xstack=inputs=$n:layout=${l%|}:fill=black" -frames:v 1 -q:v 3 "$o"; fi
