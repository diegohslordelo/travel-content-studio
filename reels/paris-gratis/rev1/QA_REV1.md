# QA · Reel "Tudo que fizemos de graça em Paris em um dia" · REV1 (03/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits.** Mesmo método do Reel "Barcelona de graça" (`reels/barcelona-gratis/`, REV2/REV3, branch `claude/kind-ritchie-xkru1r`): cor da filmagem sem conversão, sem som, sem texto gravado.

**Pedido do Diego (03/12/2026):** "Reels bem simples, só junte as imagens, comece com 3 segundos no gancho, os vídeos dos pontos turísticos devem ter no máximo 2,5 segundos. Finaliza na torre brilhando. Coloque o take do Panteão e não precisa colocar os Jardins de Luxemburgo. Basicamente serão os pontos turísticos dos slides do carrossel que criamos."

**Suposição:** o carrossel não está no repositório, no Drive nem nos artifacts. A lista foi refeita pela linha do tempo de Paris (`acervo/paris/linha_do_tempo.md`, 17/03/2026), com os pontos gratuitos do dia, na ordem em que foram visitados. **Se o carrossel tiver outra lista, troca-se só o `CORTES` do script.**

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_paris-gratis_rev1.mp4` | Final: 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020 (tag `hvc1`), faixa de áudio muda, **33,50 s** |
| `reel_paris-gratis_rev1_previa.mp4` | Prévia leve (540 × 960), também HLG |
| `tempos.json` | Cortes, fonte, entrada, texto e tremor medido de cada corte |
| `qa_frames/folha_cortes_visualizacao_sdr.jpg` | Início, meio e fim de cada corte. Convertido para SDR só para visualizar; o vídeo não passa por essa conversão |

Script: `../scripts/reel.py`, roda de dentro de `reels/paris-gratis/` (brutos em `fonte/`, fora do git).

## Texto para digitar no Edits

```
0,0–3,0 s    Tudo que fizemos de graça em Paris em um dia
3,0–5,5 s    Trocadéro (vista da Torre Eiffel) / 0 euros
5,5–8,0 s    Arco do Triunfo (por fora) / 0 euros
8,0–10,5 s   Champs-Élysées / 0 euros
10,5–13,0 s  Praça da Concórdia / 0 euros
13,0–15,5 s  Jardim das Tulherias / 0 euros
15,5–18,0 s  Pirâmide do Louvre (por fora) / 0 euros
18,0–20,5 s  Terraço da Galeries Lafayette / 0 euros
20,5–23,0 s  Cúpula da Galeries Lafayette / 0 euros
23,0–25,5 s  Notre-Dame / 0 euros
25,5–28,0 s  Notre-Dame por dentro / 0 euros
28,0–30,5 s  Panteão (por fora) / 0 euros
30,5–33,5 s  Torre Eiffel brilhando / 0 euros
```

## Cortes

| Tempo (s) | Corte | Fonte | Tremor (px/quadro) |
|---|---|---|---|
| 0,00–3,00 | Gancho: selfie do Diego e da Marina com a Torre Eiffel (Campo de Marte) | IMG_2761, 1,50 s | 6,0 |
| 3,00–5,50 | Trocadéro, a câmera vira e revela a torre | IMG_2785, 6,70 s | 11,1 (panorâmica, de propósito) |
| 5,50–8,00 | Arco do Triunfo | IMG_2860, 0,50 s | 1,3 |
| 8,00–10,50 | Champs-Élysées | IMG_2886, 2,80 s | 2,7 |
| 10,50–13,00 | Praça da Concórdia (obelisco) | IMG_2906, 3,30 s | 4,8 |
| 13,00–15,50 | Tulherias, com o obelisco ao fundo | IMG_2944, 1,00 s | 0,3 |
| 15,50–18,00 | Louvre, Marina andando entre as pirâmides | IMG_3023, 0,50 s | 2,3 |
| 18,00–20,50 | Ópera Garnier vista do terraço da Galeries Lafayette | IMG_3062, 0,50 s | 5,0 |
| 20,50–23,00 | Cúpula da Galeries Lafayette | IMG_3066, 1,00 s | 3,1 |
| 23,00–25,50 | Notre-Dame, fachada | IMG_3103, 1,00 s | 1,8 |
| 25,50–28,00 | Notre-Dame, nave | IMG_3115, 1,00 s | 2,6 |
| 28,00–30,50 | Panteão no fim da tarde (rue Soufflot) | IMG_3133, 0,10 s | 2,5 |
| 30,50–33,50 | **Final: Torre Eiffel piscando às 20h**, vista da ponte de Bir-Hakeim | IMG_3172, 0,50 s | 0,1 |

Gancho e final: 3 s. Pontos turísticos: 2,5 s cada (o máximo pedido).

## Observações

- **Gancho:** o IMG_2761 foi gravado com o celular de lado e o arquivo tem a orientação errada (toca deitado no Drive). O script lê o quadro bruto e gira 180°, o que deixa a imagem em pé. Recorte 9:16 nos dois rostos com a torre atrás.
- **Final:** o IMG_3172 (20:00) é o único plano aberto em que a torre está **piscando** (as luzes brancas do espetáculo de hora em hora). O IMG_3170 mostra a torre só acesa, sem piscar.
- **Fora, como pedido:** Jardim de Luxemburgo. Também ficaram de fora o almoço e o crepe (são pagos) e o Campo de Marte como item separado (aparece no gancho).
- **Terraço da Galeries Lafayette:** no recorte 9:16 cabe a Ópera Garnier, mas não a torre ao fundo (estão longe uma da outra no quadro). Se preferir a torre, troca para o IMG_3063.
- **Gratuidade a conferir antes de postar:** o terraço da Galeries Lafayette e a entrada na Notre-Dame eram gratuitos em 17/03/2026 (a Marina fala da entrada gratuita da Notre-Dame no IMG_3113). Vale confirmar se continuam, porque a legenda diz "0 euros".
- **No Edits, o vídeo deve abrir como HDR**, como os vídeos do próprio iPhone.
- Sem `keen` e sem música: o vídeo sai mudo, como o de Barcelona (o Diego põe o som no app).
