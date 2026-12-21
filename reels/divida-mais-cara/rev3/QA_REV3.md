# QA · Reel "A dívida mais cara do mundo" · REV3

**Veredito: ajustar.** Os pontos em aberto são os mesmos da REV2 (`../rev2/QA_REV2.md`).

## O que mudou

Pedido do Diego em 21/12/2026: "no final você cortou um pouquinho antes".

A REV2 terminava em 58,50 s, quando o Whisper marca o fim de "depois.". O áudio original continua até **59,30 s**: é a cauda da palavra e da música. Logo depois vêm 0,2 s de silêncio e o áudio recomeça do início, que é o ponto de volta do Reel original.

A REV3 termina em 59,30 s, com os 0,8 s que faltavam. O último corte (Veneza, IMG_6098) passou a ir de 56,40 a 59,30 s. Imagens, texto e áudio são os mesmos da REV2, que não foi alterada.

Medição do áudio do arquivo final: o último 0,1 s antes de 59,30 está em −27,6 dB, e o arquivo acaba antes do silêncio.

## Entregas

- `rev3/reel_divida_rev3.mp4`: HEVC 10 bits HLG, 1080 × 1920, 59,30 s, só com o áudio original.
- `rev3/reel_divida_rev3_previa.mp4`: H.264 SDR 720p, mesmo áudio.

Scripts: `scripts/reel_rev3.py` e `scripts/texto_rev3.py`.

## Falta ouvir (Diego)

- O fim do vídeo e a volta para o início.
- A sincronia da legenda.
