#!/bin/bash
# encode.sh frames_dir duração saida.mp4 "t1 t2 t3..." [trilha]
# Monta o MP4 do Reel: quadros + sons de notificação nos tempos indicados + música de fundo (sempre).
# trilha: 1-pulso | 2-clareza | 3-foco (padrão: 1-pulso). Áudio final normalizado em -16 LUFS.
D=$1; DUR=$2; OUT=$3; CUES=($4); TR=${5:-1-pulso}
DIR=$(cd "$(dirname "$0")" && pwd)
ARGS=(-framerate 30 -i $D/%04d.jpg -i "$DIR/trilhas/trilha-$TR.m4a")
FO=$(python3 -c "print(round($DUR-1.8,2))")
FC="[1:a]atrim=0:$DUR,asetpts=N/SR/TB,afade=t=in:d=0.8,afade=t=out:st=$FO:d=1.8,volume=0.42[pad];"
MIX="[pad]"; N=1
for c in "${CUES[@]}"; do N=$((N+1)); ARGS+=(-f lavfi -t 0.35 -i "sine=frequency=1320:sample_rate=44100")
 ms=$(python3 -c "print(int(float('$c')*1000+50))"); FC+="[$N]afade=t=out:st=0.02:d=0.33,volume=0.32,adelay=$ms|$ms[c$N];"; MIX+="[c$N]"; done
FC+="${MIX}amix=inputs=$N:normalize=0,apad=whole_dur=$DUR,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
ffmpeg -y -loglevel error "${ARGS[@]}" -filter_complex "$FC" -map 0:v -map "[aout]" -c:v libx264 -pix_fmt yuv420p -crf 19 -profile:v high -r 30 -c:a aac -b:a 160k -ar 44100 -t $DUR -movflags +faststart $OUT
