# QA · Reel "Ir pra Amsterdam é muito caro" · REV2 (14/12/2026)

**Veredito: pronto para o Diego pôr o texto e a CTA no Edits.**

**Pedido do Diego (14/12/2026):** "deixe um espaço de 3 segundos no final para uma CTA".

## O que mudou em relação à REV1

| | REV1 | REV2 |
|---|---|---|
| Take final (canal ao entardecer, IMG_2068 a partir de 0,00 s) | 3 s (25,5–28,5) | 6 s (25,5–31,5), no mesmo plano contínuo |
| Espaço para a CTA | não tinha | **28,5–31,5 s** |
| Duração total | 28,50 s | 31,50 s |

O gancho e os 9 lugares não mudaram: mesmos cortes, entradas e tempos da REV1 (`../rev1/QA_REV1.md`).

**Por que o próprio canal, e não um plano novo:** a CTA entra sobre a mesma imagem, sem corte. O plano é estável até cerca de 6 s (tremor medido de 0,1 a 0,4), e o tremor só sobe depois de 6,5 s. O barco atravessa o quadro e ainda está em cena no último quadro (`qa_frames/final_cta.jpg`).

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_amsterdam-gratis_rev2.mp4` | Reel, 31,50 s, 1080 × 1920, 24 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa de áudio muda |
| `reel_amsterdam-gratis_rev2_previa.mp4` | Prévia leve (540 × 960, HLG) |
| `tempos.json` | Cortes, fontes, entradas e texto |
| `qa_frames/final_cta.jpg` | Heineken, o take final e o trecho da CTA. Os quadros foram convertidos para SDR só para visualizar aqui |

Script: `../scripts/reel_rev2.py`, que roda de dentro de `reels/amsterdam-gratis/`.

## Texto para digitar no Edits

```
0,0–3,0 s    Ir pra Amsterdam é muito caro
3,0–5,5 s    Canais de Amsterdam / 0 euros
5,5–8,0 s    Praça Dam / 0 euros
8,0–10,5 s   Bloemenmarkt (mercado das flores) / 0 euros
10,5–13,0 s  Munttoren / 0 euros
13,0–15,5 s  Rio Amstel / 0 euros
15,5–18,0 s  Rijksmuseum (por fora) / 0 euros
18,0–20,5 s  Vondelpark / 0 euros
20,5–23,0 s  Mercado Albert Cuyp / 0 euros
23,0–25,5 s  Heineken Experience (por fora) / 0 euros
25,5–28,5 s  (final, sem texto)
28,5–31,5 s  CTA
```

## Observações

- **Onde pôr a CTA:** o terço de baixo é água com reflexo rosa e muda pouco, e o céu rosa ocupa o alto. Os dois aguentam texto. O meio tem as casas e o barco, que se move da esquerda para a direita.
- **Marca na CTA:** nos Reels, o DS V2 entra só no CTA final (CLAUDE.md, 6). Se a CTA for com a marca, vale o checklist do DS nesse trecho. Se for só texto do Edits, como o resto do vídeo, fica no padrão da REV1.
- **Vídeos fora do git:** o `.mp4` e a prévia não estão no commit, como na REV1. A cota de Git LFS do repositório acabou e o GitHub recusa o envio. Os dois saem de `scripts/reel_rev2.py`.
