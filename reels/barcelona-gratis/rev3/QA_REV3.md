# QA · Reel "Ir pra Barcelona é muito caro" · REV3, versões A e B (01/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits e escolher a versão.** A REV3 parte da REV2 (`../rev2/QA_REV2.md`, que não foi alterada): mesma cor (HEVC 10 bits HLG / BT.2020, sem conversão), sem som, sem texto gravado e os mesmos 9 cortes de 2,5 s.

**Pedidos do Diego (01/12/2026):**
1. "Coloca um take no final bem geral de Barcelona, pode ser da vista no Park Güell, 3 segundos."
2. "Faça dois vídeos: um com o vídeo de eu andando no gancho e outro com o vídeo de selfie, 3 segundos nos dois" (a selfie é a IMG_1203, enviada por ele).

## Entrega

| Arquivo | Gancho (3 s) | Duração |
|---|---|---|
| `reel_barcelona-gratis_rev3_A.mp4` | Diego andando de costas até o Arco do Triunfo (IMG_0781, 4,00–7,00 s) | 28,50 s |
| `reel_barcelona-gratis_rev3_B.mp4` | Selfie do Diego com a Marina subindo a escadaria da Sagrada Família (IMG_1203, 0,00–3,00 s) | 28,50 s |
| `…_previa.mp4` | Prévias leves (540 × 960, HLG) | |
| `tempos.json` | Cortes e texto de cada versão | |
| `qa_frames/gancho_e_final_A.jpg` e `_B.jpg` | Começo, meio e fim do gancho e do final. Convertidos para SDR só para visualizar aqui | |

Formato das duas: 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020, tag `hvc1`, faixa de áudio muda. Script: `../scripts/reel_rev3.py`.

## Linha do tempo (igual nas duas)

| Tempo (s) | Corte |
|---|---|
| 0,00–3,00 | Gancho (A ou B) |
| 3,00–25,50 | Os 9 cortes da REV2, 2,5 s cada (Sagrada → Casa Batlló e Casa Milà) |
| 25,50–28,50 | **Final: vista do Park Güell** |

**Final:** o take sai do vlog exportado (`copy_71526AEF….mov`, 1846,30–1849,30 s), já que os brutos do 3º dia não estão no Drive. A câmera faz uma panorâmica para a esquerda: o mar e a cidade e, no meio do plano, **a Sagrada Família entra no quadro**. O recorte 9:16 fica parado no lado esquerdo do quadro (x 0–972 de 3840), com aproximação de 1,25× ancorada embaixo (y 432–2160), para a cidade ocupar cerca de 30% da tela. O céu estava nublado nesse dia, e a cor é a da filmagem.

## Texto para digitar no Edits (as duas versões)

```
0,0–3,0 s    Ir pra Barcelona é muito caro
3,0–5,5 s    Vista da Sagrada Família / 0 euros
5,5–8,0 s    Montjuïc / 0 euros
8,0–10,5 s   Barceloneta / 0 euros
10,5–13,0 s  Arco do Triunfo / 0 euros
13,0–15,5 s  Parque da Cidadela / 0 euros
15,5–18,0 s  La Rambla / 0 euros
18,0–20,5 s  Muro do Beijo / 0 euros
20,5–23,0 s  Catedral de Barcelona (por fora) / 0 euros
23,0–25,5 s  Casa Batlló e Casa Milà (por fora) / 0 euros
25,5–28,5 s  (final, sem texto ou com o que o Diego quiser)
```

## Observações

- **Versão B:** o gancho mostra a Sagrada Família, e o 1º item da lista também é a Sagrada. Fica a Sagrada duas vezes seguidas (selfie, depois a vista de fora). Se incomodar, dá para trocar a ordem dos itens só na B.
- **Selfie (B):** a câmera balança com a caminhada. A estabilização só suaviza o tremor; o movimento da selfie fica, porque é o jeito natural do plano.
- **IMG_1203:** filmada na Sagrada Família (GPS 41,4035 N, 2,1734 E); a data do arquivo é 18/10/2026, o que indica uma exportação, não a data da viagem.
