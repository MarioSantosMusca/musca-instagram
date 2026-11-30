#!/bin/bash
# encode.sh frames_dir duration out.mp4 "t1 t2 t3..."
D=$1; DUR=$2; OUT=$3; CUES=($4)
ARGS=(-framerate 30 -i $D/%04d.jpg -f lavfi -t $DUR -i "sine=frequency=110:sample_rate=44100")
FC="[1]volume=0.03,afade=t=in:d=1.5,afade=t=out:st=$(echo "$DUR-2"|bc):d=2[pad];"
MIX="[pad]"; N=1
for c in "${CUES[@]}"; do N=$((N+1)); ARGS+=(-f lavfi -t 0.35 -i "sine=frequency=1320:sample_rate=44100")
 ms=$(python3 -c "print(int(float('$c')*1000+50))"); FC+="[$N]afade=t=out:st=0.02:d=0.33,volume=0.32,adelay=$ms|$ms[c$N];"; MIX+="[c$N]"; done
FC+="${MIX}amix=inputs=$N:normalize=0,apad=whole_dur=$DUR[aout]"
ffmpeg -y -loglevel error "${ARGS[@]}" -filter_complex "$FC" -map 0:v -map "[aout]" -c:v libx264 -pix_fmt yuv420p -crf 19 -profile:v high -r 30 -c:a aac -b:a 128k -ar 44100 -t $DUR -movflags +faststart $OUT
