# QA · REV1 · Reel "Não vá pra Roma sem saber disso" (tela verde)

**Entrega:** `rev1/reel_roma-dicas_rev1.mp4` (52,77 s, 1080 × 1920, 30 qps, H.264 + AAC 48 kHz, −14,0 LUFS, pico −1,3 dBTP, sem música), prévia leve `rev1/reel_roma-dicas_rev1_previa.mp4`, capa `rev1/capa_roma-dicas_rev1.jpg` e folhas `rev1/qa_frames/` (uma imagem por cena e uma por segundo). Feito em 29/11/2026 a partir das tomadas que o Diego gravou no quarto no mesmo dia (Drive `Youtube/Italia/Roma/Reel`).

**Pedido do Diego (29/11/2026):** Reel em tela verde sobre o roteiro de dicas de Roma, com ele no canto inferior direito. Gancho escrito "Não vá pra Roma sem saber disso." com uma palavra em amarelo mostarda. Imagens marcantes de Roma, tudo muito bem ilustrado: Fórum e Palatino quando ele fala deles, os tipos de ingresso, fotos de Trastevere e o pôr do sol do acervo na dica extra. Legenda que acende com a voz. **Sem o som `keen`.**

## O que foi feito

| Item | Como ficou | Origem |
|---|---|---|
| Formato | Tela verde (Trello 02): o Diego recortado por IA (RobustVideoMatting ResNet50, `scripts/recorte.py`), fixo no canto inferior direito, com as imagens atrás | Pedido do Diego; FORMATOS_TRELLO.md |
| Posição do Diego | A cabeça fica com 275 px de largura, topo em y 1160 e centro em x 800 em **todas** as tomadas (escala e posição medidas na máscara de cada trecho). A base do quadro sempre passa da borda da tela, e a borda esquerda do quadro some num degradê da máscara (sem corte reto no ombro) | Julgamento; Reel de Florença como referência |
| Gancho | "NÃO VÁ PRA / **ROMA** / SEM SABER DISSO." em Anton, x 72, cada linha na palavra dita; "ROMA" em âmbar `#E0AE5C` (o destaque do formato, o "amarelo mostarda"). Larguras medidas na fonte: todas ≤ 872 px | Pedido do Diego; CLAUDE.md 12 (gancho da Grand-Place) |
| Legenda | Grupos de 1 a 4 palavras, centrados em x 540, y 1020 (acima da cabeça do Diego); cada palavra fica âmbar quando é dita (alinhamento forçado wav2vec2). Números como se escreve ("7 dias", "30 dias"). Maior linha: 782 px (≤ 800) | CLAUDE.md 12; FORMATOS_REELS.md 6 |
| Voz | 8 tomadas decupadas no silêncio, sem acelerar: 52,17 s de fala. Pausas cortadas: 0,33 s em "arrepender. / Vale" e 0,72 s antes de "E o terceiro" | CLAUDE.md 12 |
| Imagens | Acervo sem tratamento de cor (só HLG → SDR técnico, Reinhard npl 203), recortado em 9:16 e estabilizado. Fotos em sRGB pelo perfil embutido, com aproximação lenta. Sem sombreado na base da tela. A sombra das letras fica | CLAUDE.md 12 |
| Sons | `PDX_swish` nos 2 cartões (−6 dB), `PDX_pagina` no leque de ingressos (−8 dB), `PDX_impacto` em "7 dias" e "30 dias" (−4 dB), *clack* do DS no CTA (−6 dB). **Sem `keen`**, sem música | Pedido do Diego; REFERENCIA_EDICAO_FORMATOS.md 4.1 |
| Fundo das animações | **Nada de fundo preto** (pedido do Diego, 29/11/2026): mapas, ingressos e calendários ficam sobre uma imagem de Roma com véu escuro `#14120F` a **40% (60% de transparência)**. Mapa: Fórum visto do Palatino (IMG_5334); ingressos: dentro do Coliseu (IMG_5260); "se programar": o Fórum (IMG_5316); 7 dias: continua a arena (IMG_5278); 30 dias: continua o subterrâneo (IMG_5261); mapa de Trastevere: telhados vistos da subida do Gianicolo (IMG_5503). Sobre a foto, o traço do mapa fica mais forte e as ruas saem | Pedido do Diego |
| DS V2 | Só no CTA: placa "SALVA PRA QUANDO FOR PRA / ROMA →", que gira para "SEGUE O PERFIL / @PRIMEIRODIAEM →" em "me segue", com *clack* | CLAUDE.md 6 (DS só no CTA) |

## Linha do tempo (fala gravada × imagem)

| Tempo (s) | Fala | Imagem | Cena |
|---|---|---|---|
| 0,00–3,07 | Não vá pra Roma sem saber dessas três coisas. Sem elas você | Coliseu entre os ciprestes (IMG_5252, 26/12 8h49) + gancho | gancho_coliseu |
| 3,07–5,33 | gasta mais e ainda deixa de conhecer um lugar incrível. | Pôr do sol no Gianicolo (IMG_5519), que volta no fim | teaser_por_do_sol |
| 5,33–7,33 | Primeiro, o ingresso do Coliseu inclui a entrada no | Arcos do Coliseu (IMG_5255) | coliseu_arcos |
| 7,33–8,83 | Fórum Romano e no Monte Palatino, | Cartões de foto caindo na palavra: Fórum (foto IMG_5331) e Palatino (foto IMG_5335, Orti Farnesiani) | cartoes_forum_palatino |
| 8,83–11,10 | então reserva o dia inteiro pra você conhecer esses três, | Mapa sobre o Fórum (IMG_5334, véu 40%): Coliseu, Fórum e Palatino colados; o sol cruza o céu em "o dia inteiro" | mapa_tres |
| 11,10–13,20 | que você não vai se arrepender. Vale muito a pena, | O Fórum visto do Palatino (IMG_5317) | forum_panorama |
| 13,20–15,53 | tem muita história lá e muita coisa pra ver. Segundo, | Colunas e Via Sacra (IMG_5313) | forum_colunas |
| 15,53–16,87 | o Coliseu tem vários tipos de ingressos. | Quatro ingressos abrindo em leque (ilustração) sobre o Coliseu por dentro (IMG_5260, véu 40%) | ingressos |
| 16,87–18,83 | E pra pagar barato tem que se programar. | Calendário com um dia circulado, sobre o Fórum (IMG_5316, véu 40%) | calendario_programar |
| 18,83–22,20 | O primeiro é o mais básico, que te dá acesso a esses três pontos turísticos que eu falei mais cedo. | Ingresso "1 · O MAIS BÁSICO": Coliseu, Fórum Romano e Palatino entram um a um | bilhete_basico |
| 22,20–25,13 | O segundo é a arena, que te dá acesso a um lugar onde aconteciam as batalhas, | A arena vista da arquibancada, com gente no piso (IMG_5278) + etiqueta "2 · ARENA" | arena |
| 25,13–26,77 | e abre com sete dias de antecedência. | "7 · DIAS DE ANTECEDÊNCIA", com 7 dias acesos no calendário, sobre a arena (IMG_5278, véu 40%) | calendario_7 |
| 26,77–29,33 | E o terceiro e o quarto são o subterrâneo e o terraço, | Um plano com os dois (IMG_5261): "3 · SUBTERRÂNEO" com seta para o hipogeu e "4 · TERRAÇO" com seta para os andares de cima | subterraneo_terraco |
| 29,33–31,10 | e eles se abrem com trinta dias de antecedência. | "30 · DIAS DE ANTECEDÊNCIA", com o mês inteiro aceso, sobre o subterrâneo (IMG_5261, véu 40%) | calendario_30 |
| 31,10–34,10 | Eu vou deixar o link oficial aqui na legenda, e é o lugar onde vende mais barato. | Coliseu (IMG_5252) + "LINK OFICIAL", "NA LEGENDA ↓", "MAIS BARATO" | link_oficial |
| 34,10–35,80 | E a terceira dica é uma dica de hospedagem. | O mapa atravessa o rio até Trastevere, sobre os telhados de Roma (IMG_5503, véu 40%); pino com cama e "HOSPEDAGEM" | mapa_trastevere |
| 35,80–37,50 | Se você gosta de ruas charmosas, | Rua de Trastevere com lanternas e hera (Commons, CC BY-SA 4.0) | ruas_charmosas |
| 37,50–39,40 | restaurantes na rua, um clima bem italiano, | A carbonara num restaurante de Trastevere (foto do Diego, 27/12 19h22; o prato tem "Trastevere" escrito) | carbonara |
| 39,40–41,83 | se hospeda em Trastevere, que você não vai se arrepender. | Rua com hera e buganvília (Commons, CC BY-SA 4.0) + "TRASTEVERE" | trastevere |
| 41,83–43,53 | E a dica extra, reserva um fim de tarde | Selfie do Diego com a família no Piazzale Garibaldi no fim da tarde (foto IMG_5517, 27/12 16h27) | fim_de_tarde |
| 43,53–52,77 | pra Piazzale Garibaldi, que você não vai se arrepender da vista… + CTA | A vista do Piazzale no pôr do sol (IMG_5519) + etiqueta "PIAZZALE GARIBALDI"; a placa do CTA entra em "salva" | piazzale_vista |

## Fala gravada × roteiro (FORMATOS_REELS.md, 9.5)

A fala gravada manda. O Diego reescreveu o roteiro de 29/11 ao gravar:

| Roteiro (resposta anterior) | Fala gravada (o que está no Reel) |
|---|---|
| Dica 1: antecedência dos ingressos | Dica 1: **o ingresso do Coliseu inclui o Fórum Romano e o Monte Palatino; reserve o dia inteiro** (fato novo, conferido) |
| Arena 7 dias, subterrâneo e terraço 30 dias | Dica 2: **4 tipos de ingresso** (básico, arena 7 dias, subterrâneo e terraço 30 dias) + **"vou deixar o link oficial na legenda, é onde vende mais barato"** |
| Trastevere: ruas estreitas, mesas na calçada | Dica 3: Trastevere, com "ruas charmosas, restaurantes na rua, um clima bem italiano" |
| Gianicolo, Piazzale Giuseppe Garibaldi, vista e "pertinho de Trastevere" | Dica extra: "reserva um fim de tarde pra Piazzale Garibaldi… a vista que tem de lá de cima" (sem o "pertinho de Trastevere") |
| CTA: "Salva esse vídeo…" | CTA: "Já salva esse vídeo pra quando você for pra Roma **e me segue** que eu dou dicas de viagem toda semana aqui no perfil" |

**Tomadas:** de 11 arquivos, 8 entraram. Ficaram de fora `524658f4` (outra tomada da dica 3, menos descritiva), `245fed0d` (dica extra curta) e `5ef41865` (interrompida). Ver `edicao.json`, "tomadas_fora".
**Corte dentro de fala:** saiu "e todos dão", depois de "mais cedo" (frase interrompida, FORMATOS_REELS.md 9.5.3).

## Fatos (conferidos em 29/11/2026)

| Fato no Reel | Fonte |
|---|---|
| O ingresso do Coliseu inclui o Fórum Romano e o Palatino | Parco archeologico del Colosseo, páginas de ingresso (colosseo.it), e guias que citam o site oficial |
| Full Experience **Arena**: venda on-line a partir de **7 dias** antes da visita | https://colosseo.it/en/tickets/full-experience-arena/ |
| Full Experience **Subterrâneo e Arena**: **30 dias** antes | https://colosseo.it/en/tickets/full-experience-underground-arena/ |
| Full Experience **Terraço (Attic)**: **30 dias** antes | https://colosseo.it/en/tickets/full-experience-attic/ (a página em inglês e a em italiano divergem no limite de pessoas por visita, 8 × 25; isso não está no Reel) |
| "o lugar onde vende mais barato" | Afirmação do Diego. É coerente com o site oficial (`ticketing.colosseo.it`) vendendo pelo preço de tabela e com revendedores cobrando mais, mas nenhum preço aparece no Reel |

Os prazos mudaram com o sistema novo de 2025: **confira em `ticketing.colosseo.it` antes de postar** (legenda_post.md).

## Medições (scripts/reel.py conferir)

| # | Ponto | Resultado |
|---|---|---|
| 1 | Duração | 52,77 s (pedido: 45–60 s) ✔ |
| 2 | Formato | 1080 × 1920, 30 qps, H.264 + AAC 48 kHz ✔ |
| 3 | Vídeo do acervo ≥ 2 s | Todas as cenas de vídeo têm de 2,00 a 9,23 s ✔. Fotos e animações: de 1,33 a 3,37 s (FORMATOS_REELS.md, 5.1) |
| 4 | Trecho dentro do plano, sem esticar | ✔ (o script para com erro se não couber); nenhum vídeo em câmera lenta |
| 5 | Tremor | Estabilizado na janela do recorte. Restam 17,5 px da fonte em `coliseu_arcos` (≈ 0,9% da largura) e mais no fundo desfocado do ingresso básico; nos demais, ≤ 2 px |
| 6 | Imagem na palavra | 18 de 20 cortes detectados no quadro exato (±0,05 s). Os 2 sem corte detectado são os cartões (o fundo continua o mesmo Coliseu, desfocado) e as colunas do Fórum (cores parecidas): estão no quadro certo pelas props |
| 7 | Legenda | 77 grupos em 1 linha, a maior com 782 px; centro x 540 ✔ |
| 8 | Áudio | −14,0 LUFS integrados, pico −1,3 dBTP ✔ |
| 9 | Texto na tela só do que é falado | ✔, exceto o gancho, escrito como o Diego pediu ("…sem saber disso"; a fala é "…sem saber dessas três coisas") |
| 10 | Créditos | `creditos.md`: duas fotos CC BY-SA 4.0 que **exigem crédito na legenda do post** |

## Franqueza: o que não ficou como pedido, e por quê

1. **Prints do site oficial:** o `ticketing.colosseo.it` bloqueia navegador automático (verificação anti-robô) e não tentei contornar. No lugar dos prints entraram animações próprias com as palavras da fala: ingressos em leque, o ingresso básico, calendários de 7 e 30 dias e o "link oficial". **Para pôr os prints reais:** tire 2 ou 3 prints da tela de ingressos no celular (lista de ingressos e prazo da Arena) e mande na pasta Reel do Drive. Eles entram em `bilhete_basico` e `link_oficial` numa REV2.
2. **Fotos de Trastevere:** o acervo não tem rua de Trastevere (só a carbonara, que entrou, e uma vitrine em neon que não serve). Entraram 2 fotos do Wikimedia Commons (CC BY-SA 4.0), que exigem crédito. Se preferir sem crédito, a alternativa é trocar por fotos próprias.
3. **Dois CTAs na fala:** o vídeo pede "salva" e "me segue". A referência de conteúdo recomenda um CTA único. Mantive porque foi gravado assim; a placa mostra os dois em sequência e a legenda do post pede só "salva". Num próximo Reel, vale testar com um CTA só.
4. **Mapa:** é ilustração sobre foto (traço, sem textura de foto), com os lugares na posição real aproximada. O rio Tibre e as ruas são simplificados, sem nomes, porque os nomes não estão na fala.

## Conferir no ouvido (o Claude não escuta áudio)

- "pra você conhecer" e "pra ver" (5–15 s): o Whisper ouviu "para"; a legenda diz "pra".
- "se hospeda em Trastevere" (39,5 s): o Whisper ouviu "esse é o hospedagem Trastevere". O alinhamento forçado preferiu "se hospeda em" (0,91 contra 0,86 de probabilidade média). Se você disse outra coisa, a legenda muda.
- As emendas: "mais cedo. / O segundo" (≈ 22,1 s; saiu "e todos dão") e "arrepender. / Vale" (≈ 12,4 s).
- Volume dos efeitos (`PDX_*` a −4/−6/−8 dB da voz), principalmente o impacto em "7 dias" e "30 dias".

## Exceções deste Reel (não viram regra)

- **Sem `keen`** no fim do gancho: pedido do Diego para este Reel (29/11/2026). A regra geral de 01/11/2026 (CLAUDE.md, 12) não muda.
- **Gancho escrito diferente da fala** ("sem saber disso"): pedido do Diego.

## Para refazer

De dentro de `reels/roma-dicas/`: `transcrever.py` → `segmentar.py` → `preparar.py` → `alinhar.py` → `recorte.py` → `estabilidade.py` → `reel.py props|broll|fotos|sons|render|master|capa|quadros|conferir` (README do topo de `scripts/reel.py`). Brutos em `fonte/` (fora do git), com os IDs do Drive em `edicao.json` (tomadas) e `fontes_drive.tsv` (vídeos e fotos de Roma). Modelo de recorte: `rvm_resnet50_fp32.onnx` (link em `scripts/recorte.py`). Composição: `design-system/remotion/src/roma/` (id `ReelRoma`).
