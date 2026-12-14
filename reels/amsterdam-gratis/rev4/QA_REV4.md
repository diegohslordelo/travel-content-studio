# QA · Reel "Ir pra Amsterdam é muito caro" · REV4 (14/12/2026)

**Veredito: pronto para o Diego pôr o texto e a CTA no Edits.** O ponto 1 de "A confirmar" da REV3 (o valor da Fabel Friet) continua em aberto.

**Pedido do Diego (14/12/2026):** "Mude o take do Vondelpark, procure um melhor. No Fabel Friet, coloque a Marina provando."

A REV4 parte da REV3. Só dois cortes mudaram; tempos, texto e CTA ficam iguais.

## O que mudou

| Tempo (s) | REV3 | REV4 |
|---|---|---|
| 18,00–20,50 · Vondelpark | Chafariz no lago (IMG_1734) | **Coreto no lago** (IMG_1729 · 1,00 s; 13/03, 14h50). A câmera faz uma panorâmica lenta, e o coreto fica inteiro no quadro do início ao fim, com o reflexo na água |
| 25,50–28,00 · Fabel Friet | O Diego comendo (IMG_1817) | **A Marina provando** (IMG_1817-1 · 12,80 s; 13/03, 17h35): ela pega a batata na caixa, leva à boca e mastiga, com o canal atrás |

## Como o Vondelpark foi escolhido

Foram vistos 14 planos do parque. O tremor foi medido e o recorte 9:16 foi testado em cada um.

| Plano | Por que ficou ou saiu |
|---|---|
| **IMG_1729, o coreto** | **Ficou.** É um marco reconhecível do parque, o plano é estável e o coreto cabe inteiro no vertical |
| IMG_1720 e IMG_1720-1, a ponte de ferro | Bonitos, mas é a mesma ponte do gancho |
| IMG_1683, o lago com o salgueiro | Estável, mas no vertical sobra um lago sem nada que identifique o lugar |
| IMG_1688, o pavilhão | No vertical o prédio fica cortado embaixo, com muito céu |
| IMG_1730 e IMG_1738, os cafés do parque | Mostram um café, não o parque |
| IMG_1679, IMG_1690 e IMG_1764, as alamedas | Tremem mais e são genéricas |
| IMG_1734, o chafariz (REV3) | Trocado a pedido do Diego |

## Fabel Friet

- **Trecho:** a IMG_1817-1 já é vertical (o recorte do próprio iPhone). O trecho de 12,80 a 15,30 s é um dos mais estáveis do clipe, com tremor de cerca de 2. O começo e o meio do clipe tremem mais (3,5 a 5,8).
- **Valor:** o texto continua "6,95 euros", do recibo do vlog. Falta o Diego confirmar se é de uma porção ou das duas.

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_amsterdam-gratis_rev4.mp4` | 36,50 s, 1080 × 1920, 24 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa de áudio muda |
| `reel_amsterdam-gratis_rev4_previa.mp4` | Prévia leve (540 × 960, HLG) |
| `tempos.json` | Cortes, fontes, entradas e texto |
| `qa_frames/cortes.jpg` | Um quadro de cada corte |
| `qa_frames/vondelpark_fabel.jpg` | Os dois cortes novos, do início ao fim |

Script: `../scripts/reel_rev4.py`, que roda de dentro de `reels/amsterdam-gratis/`.

## Texto para digitar no Edits (igual à REV3)

```
0,0–3,0 s    Ir pra Amsterdam é muito caro
3,0–5,5 s    Canais de Amsterdam / 0 euros
5,5–8,0 s    Praça Dam / 0 euros
8,0–10,5 s   Munttoren / 0 euros
10,5–13,0 s  Canais à noite / 0 euros
13,0–15,5 s  Rio Amstel / 0 euros
15,5–18,0 s  Museumplein / 0 euros
18,0–20,5 s  Vondelpark / 0 euros
20,5–23,0 s  Mercado Albert Cuyp / 0 euros
23,0–25,5 s  Stroopwafel no Albert Cuyp / 3,50 euros
25,5–28,0 s  Batata da Fabel Friet / 6,95 euros
28,0–30,5 s  Heineken Experience (por fora) / 0 euros
30,5–33,5 s  (final, sem texto)
33,5–36,5 s  CTA
```

A legenda do post (`../legenda_post.md`) não muda: a lista é a mesma.
