# QA · Reel "Ah, mas Paris é muito cara..." · REV2 (18/12/2026) · aguardando aprovação do Diego

**Pedido do Diego (18/12/2026):** "pq a legenda tá com esse tom escuro?" e depois "eu quero que fique normal, sem estar escuro. tire isso, me mande um print antes pra aprovar".

## O que mudou em relação à REV1

Só o nível do branco da camada de texto (`scripts/texto_rev2.py`, constante `NIVEL`):

- REV1: o texto era desenhado em sRGB e convertido para HLG pela BT.2408, com o branco gráfico a 203 cd/m² (≈ 75% do sinal, Y 721 em 10 bits). Em apps que convertem o HLG para SDR, esse branco aparece cinza, principalmente sobre céu e fachadas claras.
- REV2: o branco do texto vai a 100% do sinal (`NIVEL = 1.0`); o amarelo `#FFC21A` do "0 euros" sobe na mesma proporção.

Imagem, cortes, textos, tamanhos, posições, contorno preto (sem sombra) e tempos são os da REV1 (`../rev1/QA_REV1.md`, `../rev1/tempos.json`). A REV1 não foi alterada.

## Aprovação

Print de comparação em `qa_frames/comparacao_texto_rev1_rev2.jpg` (conversão para SDR só para olhar; o app do Diego pode mostrar diferente). O vídeo `reel_paris-gratis_rev2.mp4` foi renderizado, fica fora do git (cota do Git LFS) e **ainda não foi enviado**. Se o branco ainda parecer escuro no app, subir `NIVEL`; se estourar em tela HDR, descer.
