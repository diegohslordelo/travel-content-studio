# QA · Reel "Tudo que fizemos de graça em Paris em um dia" · REV2 (03/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits.** A REV2 parte da REV1 (`../rev1/QA_REV1.md`, que não foi alterada). Mudam o take do Trocadéro e o CTA, que é novo.

**Pedidos do Diego (03/12/2026):**
1. "Coloque um take de 3 s da CTA no final."
2. "Melhore o take da Torre Eiffel, ela passa muito rápida, sem estar centralizada."

## O que mudou

| | REV1 | REV2 |
|---|---|---|
| Trocadéro (3,0–5,5 s) | IMG_2785: panorâmica, a torre entra pela direita e não para no centro | **IMG_2794** (0,30 s): mesmo lugar, câmera parada, torre no centro do começo ao fim. Tremor 2,4 px/quadro (era 11,1) |
| CTA | Não tinha | **33,5–36,5 s**: placa do DS V2 `SALVA PRA VIAGEM` / `PRIMEIRO DIA` + módulo de seta, na posição fixa do DS, com Chegada e *clack* |
| Duração | 33,50 s | **36,50 s** |
| Som | Mudo | Só o *clack* da placa (a −6 dB da referência de −16 LUFS, o mesmo nível da Florença). Pico de −5,1 dBFS |

## CTA

- **Texto:** rótulo `SALVA PRA VIAGEM`, destino `PRIMEIRO DIA`, módulo de seta. É o verbo do DS 2.7 para um conteúdo de referência (lista de lugares de graça favorece salvamento). Mesmo formato do CTA da Florença ("JÁ SEGUE ESSE PERFIL / PRIMEIRO DIA"). **Use o mesmo verbo na legenda do post** (DS 2.7).
- **Fundo:** a torre acesa vista da ponte de Bir-Hakeim (IMG_3151, 2,60 s, 19:47). O recorte 9:16 foi deslocado para a torre ficar inteira à direita da placa, e a seta aponta para ela. A câmera sobe devagar e revela o topo. Tremor de 1,9 px/quadro.
- **Testados e descartados:** o selfie do gancho em loop (no primeiro segundo a placa cobria o rosto do Diego), os selfies IMG_2764 e IMG_2780 (rostos na altura da placa) e a torre centralizada (a placa cobria o meio dela).
- **Implementação:** composição `CtaPlacaParis` no Remotion (`design-system/remotion/src/paris-gratis/CtaPlaca.tsx`), só a placa com fundo transparente. O Reel é HDR, então a placa (sRGB) é convertida para HLG/BT.2020 com o branco SDR no nível de referência HLG (75% do sinal, ITU-R BT.2408) e composta com o alfa sobre o plano (`../scripts/reel_rev2.py`). Medido: amarelo da face em 608 (código de 10 bits), contra 615 esperados.
- DS só no CTA (CLAUDE.md, 6): nenhum outro elemento do DS entra no Reel.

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
33,5–36,5 s  (sem texto: a placa do CTA já está no vídeo)
```

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_paris-gratis_rev2.mp4` | Final: 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020 (tag `hvc1`), **36,50 s**, áudio só com o *clack* |
| `reel_paris-gratis_rev2_previa.mp4` | Prévia leve (540 × 960), também HLG |
| `tempos.json` | Cortes, fonte, entrada, texto e tremor de cada corte |
| `qa_frames/folha_cortes_visualizacao_sdr.jpg` | Início, meio e fim de cada corte. Convertido para SDR só para visualizar (HLG 75% = branco SDR); o vídeo não passa por essa conversão |

## Conferir antes de postar

1. **O *clack* é sintetizado e ninguém o ouviu** (CLAUDE.md, pendência 7). Se não agradar com a música, abaixe ou tire no Edits.
2. **No Edits, o vídeo deve abrir como HDR.** Confira se a placa fica com o amarelo da marca depois da exportação do app.
3. As conferências da REV1 continuam valendo: gratuidade do terraço da Galeries Lafayette e da Notre-Dame, e se o carrossel tinha outra lista de pontos.
