#!/usr/bin/env bash
# Reel "Florença não quer você lá" · REV1: preparar → render (Remotion) → master → capa → folha de quadros.
# Roda de dentro de reels/florenca-nao-quer-voce/rev1:  bash scripts/render.sh   (PY = python com numpy, soundfile, scipy)
set -euo pipefail
PY=${PY:-python3}
AQUI=$(pwd)
PUB="$AQUI/_tmp/public"
RM="$AQUI/../../../design-system/remotion"
NOME=reel_florenca-nao-quer-voce_rev1

$PY scripts/preparar.py

# render: H.264 em qualidade máxima prática (CRF 10, preset slow); o Instagram recomprime na subida
( cd "$RM" && npx remotion render Florenca "$AQUI/_tmp/render.mkv" --props="$PUB/props.json" --public-dir="$PUB" \
    --codec=h264 --crf=10 --x264-preset=slow --pixel-format=yuv420p --audio-codec=pcm-16 --concurrency=4 --log=error )

# master: ganho linear + limitador (4× sobreamostragem) até −14 LUFS integrados e pico verdadeiro ≤ −1 dBTP (DS V2, 4.6)
ffmpeg -v error -y -i _tmp/render.mkv -vn -ac 2 -ar 48000 -c:a pcm_f32le _tmp/mix.wav
I=$(ffmpeg -hide_banner -nostats -i _tmp/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i _tmp/mix.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=false,aresample=48000" -c:a pcm_f32le _tmp/master.wav
ffmpeg -v error -y -i _tmp/render.mkv -i _tmp/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$NOME.mp4"
# versão para postar: o mesmo vídeo em CRF 18 (mais leve para baixar e subir), áudio copiado do master
ffmpeg -v error -y -i "$NOME.mp4" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "${NOME}_postar.mp4"

# capa: quadro com o gancho completo ("FLORENÇA NÃO QUER VOCÊ LÁ.") e a fita
ffmpeg -v error -y -ss 1.5 -i "$NOME.mp4" -frames:v 1 -q:v 2 capa_florenca-nao-quer-voce_rev1.jpg
# folha de QA: 1 quadro por segundo
mkdir -p qa_frames
ffmpeg -v error -y -i "$NOME.mp4" -vf "fps=1,scale=180:320,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{pts\:gmtime\:0\:%M\\\\\:%S}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=12x7" -frames:v 1 qa_frames/folha_1s.jpg
echo "ok: $NOME.mp4"
