# QA · Reel "Ir pra Barcelona é muito caro" · REV2 (01/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits.** A REV2 parte da REV1 (`../rev1/QA_REV1.md`, que não foi alterada): mesmos cortes, trechos, tempos e texto. Mudam só a cor e o som.

**Pedidos do Diego (01/12/2026):**
1. "Não coloque o keen": o vídeo sai **sem som nenhum**. Vale só para este Reel: a regra do `keen` no fim do gancho (CLAUDE.md, 12) não muda.
2. "As cores devem estar o mais fiel à filmagem original possível": **sem conversão de cor**. Os brutos são HEVC 10 bits HLG / BT.2020 (iPhone 17 Pro), e a REV2 sai no mesmo formato.

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_barcelona-gratis_rev2.mp4` | Final: 1080 × 1920, 30 qps, **HEVC Main 10, HLG, BT.2020** (tag `hvc1`), faixa de áudio muda, **25,00 s** |
| `reel_barcelona-gratis_rev2_previa.mp4` | Prévia leve (540 × 960), também HLG |
| `tempos.json` | Início e fim de cada corte e o texto de cada um |
| `qa_frames/cenas_visualizacao_sdr.jpg` | Um quadro por cena. **Convertido para SDR só para visualizar aqui**: o vídeo não passa por essa conversão |

Script: `../scripts/reel_rev2.py`, que roda de dentro de `reels/barcelona-gratis/`.

## O que mudou

| | REV1 | REV2 |
|---|---|---|
| Cor | HLG → SDR (Möbius), H.264 8 bits | **Sem conversão**: HLG 10 bits BT.2020, como o bruto |
| Nitidez | `unsharp` leve | Nenhuma |
| Estabilização | vidstab (8 bits, translação e rotação) | Translação por correlação de fase, em 10 bits; folga de 4%, a mesma da REV1 |
| Som | `keen` com o pico em 2,50 s | Nenhum (faixa muda) |

## Medido

| Ponto | Resultado |
|---|---|
| Formato | HEVC Main 10 · yuv420p10le · arib-std-b67 · bt2020 · 1080 × 1920 · 30 qps · 25,00 s ✅ |
| Fidelidade de cor | Montjuïc, mesmo quadro e mesmo recorte: médias Y/U/V do vídeo **681,0 / 527,7 / 502,2** e do bruto **681,0 / 527,6 / 502,3** (código 10 bits) ✅ |
| Tremor medido (px/quadro, antes da correção) | 1,5 a 4,0 em todos os planos. No Arco, 8,0, porque a câmera desce de propósito das palmeiras para o arco: o movimento fica e só o tremor é corrigido |

## Conferir antes de postar

1. **No Edits, o vídeo deve abrir como HDR**, como os vídeos do próprio iPhone. Se o app converter para SDR na exportação, a conversão é dele, e é a mesma que ele faria com o bruto.
2. O texto, como na REV1 (`../rev1/QA_REV1.md`, "Texto para digitar no Edits").
3. **Sagrada:** o recorte 9:16 corta o topo das agulhas (o mesmo da REV1).
