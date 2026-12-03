# QA · Reel "Tudo que fizemos de graça em Paris em um dia" · REV3 (03/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits.** A REV3 parte da REV2 (`../rev2/QA_REV2.md`, que não foi alterada).

**Pedido do Diego (03/12/2026):** "Você não colocou a pirâmide centralizada. Nossa viagem começou no Campo de Marte. Altere isso."

## O que mudou

| | REV2 | REV3 |
|---|---|---|
| Campo de Marte (3,0–5,5 s) | Só no selfie do gancho, sem um ponto próprio | **Novo primeiro ponto**, antes do Trocadéro: IMG_2762 (11:48, 1,50 s), a torre inteira no centro e um plano aberto do Campo de Marte. Tremor 1,5 px/quadro. O IMG_2765 foi descartado porque cortava o topo da torre no 9:16 |
| Pirâmide do Louvre (18,0–20,5 s) | IMG_3023: a Marina entre as pirâmides pequenas, com a grande no canto | **IMG_3019** (14:24, 4,60 s): o Diego andando até a pirâmide grande, com o topo no centro (x 540) do começo ao fim e a ponta inteira. Tremor 0,7 px/quadro |
| Duração | 36,50 s | **39,00 s** (CTA de 36,0 a 39,0 s) |

**Pirâmide centralizada:**
- **O problema:** a câmera vira devagar no take, e o topo da pirâmide anda de x 0,483 a 0,569 do quadro horizontal em 2,5 s (medido no bruto).
- **O acompanhamento:** o recorte 9:16 segue essa linha, o que deixa a pirâmide parada no centro da tela.
- **A ponta:** ela fica quase na borda de cima do bruto. Por isso, neste corte, o recorte fica encostado no topo e a estabilização só corrige na horizontal.

O resto é a REV2: mesmos cortes, CTA com a placa do DS (`SALVA PRA VIAGEM` / `PRIMEIRO DIA →`) e o *clack*.

## Texto para digitar no Edits

```
0,0–3,0 s    Tudo que fizemos de graça em Paris em um dia
3,0–5,5 s    Campo de Marte / 0 euros
5,5–8,0 s    Trocadéro (vista da Torre Eiffel) / 0 euros
8,0–10,5 s   Arco do Triunfo (por fora) / 0 euros
10,5–13,0 s  Champs-Élysées / 0 euros
13,0–15,5 s  Praça da Concórdia / 0 euros
15,5–18,0 s  Jardim das Tulherias / 0 euros
18,0–20,5 s  Pirâmide do Louvre (por fora) / 0 euros
20,5–23,0 s  Terraço da Galeries Lafayette / 0 euros
23,0–25,5 s  Cúpula da Galeries Lafayette / 0 euros
25,5–28,0 s  Notre-Dame / 0 euros
28,0–30,5 s  Notre-Dame por dentro / 0 euros
30,5–33,0 s  Panteão (por fora) / 0 euros
33,0–36,0 s  Torre Eiffel brilhando / 0 euros
36,0–39,0 s  (sem texto: a placa do CTA já está no vídeo)
```

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_paris-gratis_rev3.mp4` | Final: 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020 (tag `hvc1`), **39,00 s**, áudio só com o *clack* |
| `reel_paris-gratis_rev3_previa.mp4` | Prévia leve (540 × 960), também HLG |
| `tempos.json` | Cortes, fonte, entrada, texto e tremor de cada corte |
| `qa_frames/folha_cortes_visualizacao_sdr.jpg` | Início, meio e fim de cada corte, convertido para SDR só para visualizar |

Script: `../scripts/reel_rev3.py` (importa a REV2 e a REV1 sem alterá-las).

## Conferir antes de postar

1. O verbo do CTA na legenda do post ("Salva pra viagem", DS 2.7).
2. **Ninguém ouviu o *clack*.** O som é sintetizado.
3. O vídeo deve abrir como HDR no Edits, com a placa no amarelo da marca.
4. **Gratuidade:** confirmar o terraço da Galeries Lafayette e a Notre-Dame.
5. **Carrossel:** confirmar se a lista bate com a dele.
