# QA · Reel "Ir pra Roma é muito caro" · REV1, versões A e B (08/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits e escolher a versão.**

**Pedido do Diego (08/12/2026):** "Monte agora no mesmo estilo, mas para Roma. Use vídeos e fotos se necessário, consulte outros branches para ver o que tem de biblioteca, qualquer coisa pegue da internet."

"Mesmo estilo" = o Reel de Barcelona na REV3 (`../../barcelona-gratis/rev3/QA_REV3.md`):
- gancho de 3 s com o Diego andando em terceira pessoa;
- 9 lugares de graça, 2,5 s cada;
- take final geral de 3 s;
- sem som, sem `keen` e sem música;
- sem texto gravado (o texto entra no Edits, com as fontes do app);
- cor da filmagem: HEVC 10 bits HLG / BT.2020, sem conversão nem ajuste.

Como no de Barcelona, saem duas versões de gancho.

## Entrega

| Arquivo | Gancho (3 s) | Duração |
|---|---|---|
| `reel_roma-gratis_rev1_A.mp4` | Diego andando até o Coliseu, entre os ciprestes; no fim ele olha para a câmera (IMG_5252, 26/12/2024 8h49, 0,00–3,00 s) | 28,50 s |
| `reel_roma-gratis_rev1_B.mp4` | Diego andando de costas na Ponte Sant'Angelo (IMG_5446, 27/12/2024 10h21, 19,00–22,00 s) | 28,50 s |
| `…_previa.mp4` | Prévias leves (540 × 960, HLG) | |
| `tempos.json` | Cortes, fontes, entradas e texto de cada versão | |
| `qa_frames/cortes_meio_A.jpg` e `_B.jpg` | Quadro do meio de cada corte | |
| `qa_frames/inicio_meio_fim.jpg` | Início, meio e fim dos ganchos, de Sant'Angelo, São Pedro, Basílica, Navona e do final | |

Os quadros de QA foram convertidos para SDR só para visualizar aqui.

**Formato das duas versões:** 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020, tag `hvc1`, faixa de áudio muda. Script: `../scripts/reel.py`, que roda de dentro de `reels/roma-gratis/`.

**Material:** só vídeos do Diego, de Roma (25 a 27/12/2024). Não precisou de foto nem de imagem da internet.
- **De onde vieram:** os 72 clipes de Roma foram baixados do Drive (`Youtube/Italia`) para `fonte/`, fora do git. Os IDs estão em `../fontes_drive.tsv`.
- **Lugar de cada clipe:** saiu do GPS de `acervo/italia/indice.tsv`, conferido nas folhas de contato.
- **Outros branches:** dois Reels de Roma já existiam, `roma-dicas` (branch `claude/modest-archimedes-v2510r`) e `roma-erros-acertos` (branch `claude/intelligent-turing-0ud2xm`). Serviram para confirmar que a IMG_5252 é o Diego andando até o Coliseu, o mesmo take do gancho do `roma-erros-acertos`.

## Linha do tempo (igual nas duas versões, menos o gancho)

| Tempo (s) | Corte | Fonte · entrada |
|---|---|---|
| 0,00–3,00 | Gancho (A ou B) | IMG_5252 · 0,00 / IMG_5446 · 19,00 |
| 3,00–5,50 | Coliseu: os arcos de perto | IMG_5255 · 14,50 |
| 5,50–8,00 | Fontana di Trevi, de frente | IMG_5067 · 4,50 |
| 8,00–10,50 | Pantheon, a fachada | IMG_5115 · 1,00 |
| 10,50–13,00 | Piazza Navona: Sant'Agnese, e entra a Fonte dos Quatro Rios | IMG_5133 · 4,60 |
| 13,00–15,50 | Castelo de Sant'Angelo, visto da ponte | IMG_5439 · 4,20 |
| 15,50–18,00 | Praça de São Pedro: panorâmica com o obelisco e a colunata | IMG_5387 · 3,30 |
| 18,00–20,50 | Basílica de São Pedro por dentro: o baldaquino e a cúpula | IMG_5407 · 41,50 |
| 20,50–23,00 | Piazza del Popolo, com o obelisco | IMG_5196 · 0,30 |
| 23,00–25,50 | Terraço do Pincio: a Piazza del Popolo vista de cima, no fim da tarde | IMG_5205 · 9,30 |
| 25,50–28,50 | **Final: pôr do sol sobre Roma, do Gianicolo** (aproximação de 1,4×) | IMG_5519 · 4,50 |

**Critério dos trechos:** tremor medido em cada clipe (correlação de fase), escolhendo a janela mais estável em que o lugar aparece inteiro. Depois disso, a estabilização por translação da REV3 de Barcelona.

**Ajuste feito na conferência:** Sant'Angelo começava em 1,50 s e o castelo saía cortado na borda direita. Passou para 4,20 s, onde ele aparece inteiro e centrado.

## Texto para digitar no Edits

```
0,0–3,0 s    Ir pra Roma é muito caro
3,0–5,5 s    Coliseu (por fora) / 0 euros
5,5–8,0 s    Fontana di Trevi (da praça) / 0 euros
8,0–10,5 s   Pantheon (por fora) / 0 euros
10,5–13,0 s  Piazza Navona / 0 euros
13,0–15,5 s  Castelo de Sant'Angelo (por fora) / 0 euros
15,5–18,0 s  Praça de São Pedro / 0 euros
18,0–20,5 s  Basílica de São Pedro (por dentro) / 0 euros
20,5–23,0 s  Piazza del Popolo / 0 euros
23,0–25,5 s  Terraço do Pincio / 0 euros
25,5–28,5 s  (final, sem texto ou com o que o Diego quiser)
```

## Fatos conferidos (08/12/2026)

| Item | Por que o texto é esse | Fonte |
|---|---|---|
| Fontana di Trevi **(da praça)** | Desde 02/02/2026, chegar à beira da fonte custa 2 €. Ver da praça continua de graça. Quando a viagem foi gravada (12/2024), não se pagava nada | [Turismo Roma](https://www.turismoroma.it/en/news/trevi-fountain-new-entry-fee-one-romes-symbols), [NPR](https://www.npr.org/2026/02/03/g-s1-108471/trevi-fountain-fee-takes-effect) |
| Pantheon **(por fora)** | A entrada custa 7 € desde 01/07/2026 (era 5 €) | [Wanted in Rome](https://www.wantedinrome.com/news/rome-raises-entry-fee-for-pantheon-from-5-to-7.html), [Ministério da Cultura](https://cultura.gov.it/luogo/pantheon) |
| Basílica de São Pedro **(por dentro)** | Entrada gratuita, sem ingresso; só há fila de segurança. A cúpula é paga | [Art Visit Guide](https://www.artvisitguide.com/st-peters-basilica-tickets-guide/), [Visit Rome](https://visitrome.com/rome/travel-guides/st-peters-basilica-complete-visitor-guide-free-entry-dome-climb-and-dress-code) |
| Coliseu e Castelo de Sant'Angelo **(por fora)** | Os dois têm ingresso para entrar. Por fora, inclusive a ponte, é grátis | Conhecimento geral; o vídeo só mostra o lado de fora |
| Navona, Praça de São Pedro, Popolo, Pincio, Gianicolo | Praças, parque e mirante públicos | |

## Observações

- **Versão A:** o gancho mostra o Coliseu de longe e o 1º item é o Coliseu de perto. Lê como "chegou", e não como repetição.
- **Versão B:** o gancho é na Ponte Sant'Angelo, e o castelo volta no 5º item, visto da mesma ponte. Se incomodar, dá para trocar a ordem só na B.
- **Basílica e Praça de São Pedro:** são planos com a câmera andando ou girando. A estabilização chega ao limite da margem (22 px) em alguns quadros. O movimento fica, mas sem tremor forte.
- **Pessoas:** a Marina aparece de costas no Coliseu. Família e desconhecidos aparecem ao fundo em Navona e São Pedro. A Marina pode aparecer (CLAUDE.md, 2), e a família da Itália também (CLAUDE.md, 10).
- **Final:** as pessoas no muro do Gianicolo não são da família. O céu é o do fim de tarde de 27/12, com a cor da filmagem.
