# QA — REV4 · Bélgica em um dia

**Pedido do Diego (19/12/2026):** "Eu não quero que você altere nada no vídeo, nenhum corte, nenhuma fala, nenhum volume, nada, a não ser as cores. [...] Eu quero a cor original que tá lá."

**Veredito:** só a cor mudou. Cortes, falas, volumes, legendas, gancho, passos e CTA são os da REV3.

## O que mudou

| | REV3 | REV4 |
|---|---|---|
| Sinal da imagem | iPhone HLG convertido para SDR (tonemap Reinhard, `npl=203`) | **HLG 10 bits do iPhone, sem conversão de cor** (BT.2020 · arib-std-b67) |
| Recorte, estabilização e aproximação lenta | feitos em SDR 8 bits | feitos nos planos Y/U/V de 10 bits, sem mexer nos valores |
| Textos, legendas e CTA (Remotion) | SDR | renderizados em SDR com alfa (ProRes 4444) e levados ao HLG pelo mapeamento BT.2408 (`npl=203`), o mesmo dos Reels de Roma, Barcelona, Amsterdam e Florença |
| Arquivo | H.264 SDR | **HEVC Main10, HLG** (tag `hvc1`), 1080 × 1920, 30 fps |

`IMG_4218` é a única fonte gravada em SDR: entra no HLG pelo mesmo BT.2408 dos textos, sem ajuste criativo.

## Conferência

- **Áudio:** o MD5 do fluxo de áudio é idêntico na REV3 e na REV4 (`b909779f9d31072251f46aabf539c186`). A voz, o swish e os volumes não mudaram.
- **Duração e quadros:** 53,000 s e 1.590 quadros, iguais aos da REV3.
- **Fidelidade de cor**, medida em 23 de 23 cenas, nos planos de 10 bits (escala 0–1023):
  - Recorte da fonte original × trecho preparado: diferença máxima de **0,50/1023** (`barco_canal`). Fica abaixo de meio passo de 10 bits, invisível.
  - Base HLG × Reel final, numa faixa sem texto (y 1450–1850): diferença máxima de **0,17/1023**.
  - Medida salva em `_tmp/medida_cor_rev4.json`.
- **Posições:** gancho, PASSO, legendas e CTA comparados quadro a quadro com a REV3 (1,0 s · 14,0 s · 30,0 s · 51,5 s): mesmas posições e tempos.
- **Ajuste técnico:** `grand_place_dia_pan` e `trem_volta` tinham o b-roll SDR de `public/broll` gerado antes da REV2, com 1 quadro a mais ou a menos (87 e 54). Os trechos HLG foram gerados de novo, com as contagens certas (86 e 55). Não muda corte nem tempo de fala.

## Como postar

- Suba o `.mp4` direto do celular, sem passar por app que converta para SDR. O Instagram aceita HLG do iPhone. Se ele aparecer lavado ou escuro no app, me avise: é sinal de conversão no envio, não do arquivo.
- **Capa:** o JPG da REV3 é SDR por natureza. Escolha a capa dentro do Instagram, a partir de um quadro do próprio vídeo, para a cor bater.
- A legenda do post continua sendo a de `rev3/legenda_post.md`.

## Pipeline (de dentro de `reels/belgica-um-dia/`)

```
REV=rev4 python3 scripts/reel.py props
REV=rev4 python3 scripts/reel.py hdr_broll
REV=rev4 python3 scripts/reel.py hdr_base
REV=rev4 python3 scripts/reel.py graficos
REV=rev4 AUDIO_DE=rev3/reel_belgica-um-dia_rev3.mp4 python3 scripts/reel.py hdr
```

Os vídeos não estão no git, porque a cota de Git LFS está esgotada. O vídeo foi entregue pelo chat.
