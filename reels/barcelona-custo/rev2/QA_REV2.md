# QA · Quanto custa Barcelona · REV2 (04/12/2026)

**Veredito: pronto para a escuta do Diego, nas três versões pedidas.** Todas com placar de dinheiro (como na recomendação da REV1); a versão sem placar sai de qualquer uma delas com o mesmo pipeline, se o Diego pedir. Recomendação para postar: **com cortes** (62,57 s), pelo motivo no fim. O Claude não ouve: a escuta é do Diego, em "Conferir no ouvido".

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_barcelona-custo_rev2_original_com-placar.mp4` | **Original**: a REV1 sem a frase repetida (f03) · 79,40 s, −14,0 LUFS, pico −1,4 dBTP, 90,0 MB |
| `reel_barcelona-custo_rev2_acelerada_com-placar.mp4` | **Acelerada**: a original com a voz 1,332× mais rápida, sem mudar o tom · **60,00 s**, −14,1 LUFS, pico −1,4 dBTP, 90,4 MB |
| `reel_barcelona-custo_rev2_cortes_com-placar.mp4` | **Com cortes**: sem acelerar, sem as partes menos úteis · **62,57 s**, −14,0 LUFS, pico −1,4 dBTP, 90,4 MB |
| `*_previa.mp4` | Prévias leves (540 × 960, 11 a 14 MB) das três |
| `capa_barcelona-custo_rev2.jpg` | Capa: o gancho completo sobre a Casa Batlló (igual nas três versões) |
| `qa_frames/cenas_<versão>_com-placar.jpg` · `qa_frames/um_por_segundo_<versão>_com-placar.jpg` | Um quadro por cena · um por segundo, de cada versão |

Formato das três: 1080 × 1920, 30 qps, H.264 + AAC 48 kHz. Os `.mp4` entram no git sem LFS (`rev2/.gitattributes`), como na REV1: cota do LFS esgotada, master em H.264 de 2 passagens com no máximo 92 MB.

## Pedido do Diego × como ficou

| Pedido (04/12/2026) | Como ficou |
|---|---|
| "Sem querer você repetiu… Deixe só uma dessas frases, deixa a culinária catalã só." | A **f03** ("Tudo isso sem deixar de conhecer o melhor da culinária de Barcelona.") saiu das três versões; fica a **f04** ("Tudo isso sem deixar de comer o melhor da culinária catalã."). A imagem da Boqueria saiu com ela; o Camp Nou cobre "o Camp Nou. Tudo isso sem deixar de" e o pa amb tomàquet entra em "comer o melhor da culinária catalã" (`edicao.json`, `falas_fora`; `cenas.json`) |
| "Tente deixar o vídeo por 60 segundos… acelerando ou tirando algumas partes que não são tão úteis" · "me manda 3 versões, a original, a acelerada e uma com cortes" | Três variantes do mesmo pipeline, cada uma em pastas próprias (`scripts/variante.py`): **original** 79,40 s · **acelerada** 60,00 s · **com cortes** 62,57 s (tabela abaixo) |

## As três versões

| | Original | Acelerada | Com cortes |
|---|---|---|---|
| Duração | 79,40 s | **60,00 s** | **62,57 s** |
| Voz | 77,80 s, na velocidade gravada | 58,40 s: a voz inteira a **1,332×**, por igual, com o tom e o timbre preservados (rubberband, formantes preservados) | 60,97 s, na velocidade gravada |
| O que sai | só a f03 | nada além da f03 | f03 + **f05, f13, f15** inteiras + o fim da **f09** (lista abaixo) |
| Cenas | 28 · média 2,84 s · 5 abaixo de 2 s | 28 (as mesmas) · média 2,14 s · **16 abaixo de 2 s**, a menor 1,17 s | 22 · média 2,84 s · 5 abaixo de 2 s |
| Legendas | 88 grupos | 88 grupos (as mesmas, no tempo acelerado) | 65 grupos |
| Gancho | QUANTO 0,08 · CUSTA 0,48 · BARCELONA? 1,93 · fim 4,76 s | 0,05 · 0,35 · 1,44 · fim 3,56 s | igual à original |
| Placar | liga em "anotou" (18,10 s), desliga em "Você não precisa" (69,43 s) | 13,58 s · 52,10 s | liga em "Começando **pelo**" (18,36 s), o total fica até o CTA (58,18 s) |
| Efeitos | `swish` 21,02 e 37,96 s · `impacto` 65,14 s | 15,76 e 28,47 s · 48,89 s | 17,82 e 34,76 s · 53,87 s |

### O que saiu na versão com cortes

| Fala | Texto | Dura | Por quê |
|---|---|---|---|
| f05 | "A gente anotou tudo e eu vou te mostrar quanto ficou a nossa viagem para lá." | 3,20 s | Transição: o gancho já perguntou quanto custa, e "Começando pelo deslocamento" abre a conta |
| f09 (fim) | "E olha que ainda assim andamos quase 20 km no primeiro dia." | 3,00 s | Curiosidade, não custo. A frase anterior ("…por isso que para gente foi necessário.") explica o passe; o corte cai na pausa de 5,08 a 5,12 s do bruto |
| f13 | "Durante o dia era comida de rua no meio dos passeios e à noite a gente se permitia gastar um pouco mais com jantar." | 5,06 s | Contexto da alimentação; o número (91 €, 30 € por dia) e a dica do mercado ficam |
| f15 | "Você não precisa escolher entre viajar pra Barcelona e economizar, você só precisa saber onde vale a pena gastar o seu dinheiro." | 5,57 s | Moral do fim. A resposta ao gancho já está na f02 ("…mas a gente visitou a Sagrada Família, o Parque Güell e até o Camp Nou") |

Saem também as cenas dessas falas (Montjuïc, a Marina andando, churros, pizza, vitrais e Arc de Triomf). As outras ficam com o mesmo plano e o mesmo corte da original.

**Por que 62,57 s e não 60 s:** só cortei onde a voz tem pausa (fim de gravação ou fim de frase). Os trechos de apoio no meio da frase ("que é um bairro mais residencial,", "De transporte na cidade,", "Para economizar aqui,", "Se você gostou,") não têm pausa: o Diego fala emendado ali (energia medida no bruto), e um corte nesse ponto pode soar como pulo, o que eu não consigo validar sem ouvir. Para chegar a 60,6 s, o corte mais seguro que sobra é o fim da f11, "isso dá mais ou menos 30 euros por dia." (−1,94 s; sai também a etiqueta POR DIA). É fim de frase, mas sem pausa limpa depois de "pessoa,". Fica a critério da escuta.

## Roteiro de cortes · versão com cortes

| Tempo (s) | Dura | Fala | Imagem (vlog) | Na tela |
|---|---|---|---|---|
| 0,00–2,43 | 2,43 | Quanto custa passar 3 dias em Barcelona | Sagrada Família com a palmeira (26:12) | Gancho: QUANTO · CUSTA · BARCELONA? |
| 2,43–4,77 | 2,33 | e conhecer os principais pontos turísticos? | Fachada da Casa Batlló (21:30) | Gancho completo |
| 4,77–7,23 | 2,47 | Sabe onde muita gente erra ao visitar Barcelona? | Plaça de Catalunya com o povo andando (20:28) | Legenda |
| 7,23–9,57 | 2,33 | Acha que economizar significa deixar de conhecer | Casa Milà (La Pedrera) (22:47) |  |
| 9,57–12,43 | 2,87 | os lugares mais famosos, mas a gente visitou a Sagrada Família, | Teto da Sagrada Família por dentro (25:23) |  |
| 12,43–14,03 | 1,60 | o Parque Güell e até | O dragão do Parque Güell (31:49) |  |
| 14,03–16,00 | 1,97 | o Camp Nou. Tudo isso sem deixar de | Bolas de Ouro no museu do Barça (1:26) |  |
| 16,00–17,87 | 1,87 | comer o melhor da culinária catalã. | Pa amb tomàquet no Tapa Tapa (32:41) |  |
| 17,87–23,43 | 5,57 | Começando pelo deslocamento, a gente foi de Madrid até Barcelona de trem e cada passagem custou 49 euros. | Plaça Reial (15:49) de fundo | Placar liga em "pelo" (€ 0,00) · **Mapa da Espanha**: Madrid e Barcelona entram quando são ditas; a linha do trem se desenha de "Madrid" a "trem" · `swish` · TREM €49 |
| 23,43–25,73 | 2,30 | Na hospedagem nós optamos por ficar no bairro Gràcia, | Esquina da Casa Vicens, em Gràcia (11:35) |  |
| 25,73–29,10 | 3,37 | que é um bairro mais residencial, e ficou 426 euros para o casal. | Fachada da Casa Vicens (11:38) | HOTEL €426 O CASAL (com placar: +€213 por pessoa) |
| 29,10–31,23 | 2,13 | De transporte na cidade, nós compramos o passe | Ônibus da TMB na Plaça de Catalunya (20:43) |  |
| 31,23–34,80 | 3,57 | de metrô e ônibus de 72 horas por 27 euros e 50. | Os dois na saída do metrô Palau Reial (0:31) | PASSE 72 H €27,50 |
| 34,80–39,53 | 4,73 | O bairro que ficamos era um pouco mais afastado dos pontos turísticos, por isso que para gente foi necessário. | Catedral de Barcelona (13:50) de fundo | **Mapa de Gràcia**: hotel → afasta → Parque Güell, Sagrada Família, Centro, Camp Nou · `swish` |
| 39,53–41,67 | 2,13 | De ingresso compramos Camp Nou 31 euros, | O Diego na sala de troféus do museu (1:31) | CAMP NOU €31 |
| 41,67–43,20 | 1,53 | Sagrada Família 25 e | Torres da Sagrada Família de baixo (23:45) | SAGRADA FAMÍLIA €25 |
| 43,20–45,13 | 1,93 | Parque Güell 18. De alimentação | Banco de trencadís do Parque Güell (30:58) | PARQUE GÜELL €18 |
| 45,13–47,47 | 2,33 | a gente gastou aproximadamente 91 euros por pessoa, | Patatas bravas no L'Anxoveta (10:36) | ALIMENTAÇÃO ≈ €91 (com placar: +€91,45) |
| 47,47–49,77 | 2,30 | isso dá mais ou menos 30 euros por dia. | Tapas do Momo (16:32) | POR DIA ≈ €30 (não soma) |
| 49,77–52,93 | 3,17 | Para economizar aqui, a gente fez mercado para tomar café da manhã no hotel. | Fachada do Mercadona, a Marina acena (9:39) |  |
| 52,93–58,20 | 5,27 | Somando tudo, ficou 455 euros por pessoa, mais ou menos 2.750 reais. | Praia da Barceloneta (7:33) | **Total** no tempo da fala · `impacto` em "455"; o total fica até o CTA |
| 58,20–62,57 | 4,37 | Se você gostou, já salva esse vídeo para sua próxima viagem. | Cascada do Parc de la Ciutadella (8:47) | Placar desliga · **CTA (DS V2)**: placa pequena (tamanho M) SALVA ESSE VÍDEO / PRÓXIMA VIAGEM → · `clack` |

A **original** é a tabela da REV1 (`../rev1/QA_REV1.md`) sem a linha da Boqueria: tudo o que vinha depois da f03 adiantou 3,33 s, e o Camp Nou e o pa amb tomàquet ganharam os tempos acima (14,03–16,00 e 16,00–17,97 s). A **acelerada** tem as mesmas cenas da original, com os tempos divididos por 1,332.

## Decisões e exceções desta revisão

1. **Voz acelerada (só na versão acelerada):** o padrão de edição (CLAUDE.md, 12) diz que "a voz nunca é acelerada". A versão acelerada é **pedido explícito do Diego** (04/12/2026) e vale só para ela; a original e a com cortes estão na velocidade gravada. A aceleração é uma só para a voz inteira (1,332× = 77,80 s ÷ 58,40 s), sem mudar o tom, com 1,6 s de cauda do CTA no fim. As palavras da legenda são as da original divididas pela mesma velocidade: é o mesmo alinhamento, sem novo erro de reconhecimento.
2. **Cenas curtas na acelerada:** 16 das 28 cenas ficam abaixo de 2 s (a menor, o dragão do Parque Güell, com 1,17 s). É consequência direta de acelerar sem tirar cenas. As animações (mapas, placar, etiquetas) continuam na velocidade normal e cabem: no mapa de Gràcia, o último ponto aparece 0,4 s antes do fim do cartão.
3. **Placar na versão com cortes:** sem a f05, o placar liga em "Começando pelo deslocamento" (€ 0,00), já com o mapa do trem na tela; sem a f15, o total fica na tela até o CTA.
4. **Sem o `keen`** nas três, como na REV1 (pedido do Diego de 03/12/2026). A regra geral (CLAUDE.md, 12) não foi alterada.
5. **As decisões da REV1 continuam valendo** (placar como exceção pedida pelo Diego, "+€213 por pessoa", mapas, Aparthotel Silver, placa do CTA no tamanho M, "≈" desenhado): `../rev1/QA_REV1.md`, "Decisões e exceções". O item 6 de lá (blocos 03 e 04 quase iguais) foi resolvido pelo Diego nesta revisão.
6. **Planos refeitos:** os recortes do vlog são os mesmos da REV1 (mesma entrada, foco e estabilização). Montjuïc, mapas, Mercadona, praia e vitrais foram recortados de novo só porque ficaram 1 quadro mais longos com o novo alinhamento; os outros foram reaproveitados (`_tmp/<versão>/broll.json`).

## Medido no vídeo final (`scripts/reel.py conferir`)

| Ponto | Original | Acelerada | Com cortes |
|---|---|---|---|
| Duração | 79,40 s | 60,00 s | 62,57 s |
| Loudness | −14,0 LUFS · pico −1,4 dBTP | −14,1 LUFS · pico −1,4 dBTP | −14,0 LUFS · pico −1,4 dBTP |
| Cortes no quadro da cena (±0,05 s) | 26 de 27; o que falta (La Pedrera → teto da Sagrada, 9,57 s) existe, mas o detector não o pega, como na REV1 | 27 de 27 | 20 de 21 (o mesmo da Pedrera) |
| Legendas | 88 grupos, a maior 798 px (limite 800) | 88 grupos, 798 px | 65 grupos, 798 px |
| Tamanho | 90,0 MB | 90,4 MB | 90,4 MB |

## Conferir no ouvido (o Claude não ouve)

1. **Acelerada:** se a voz a 1,332× soa natural ou "esticada" (artefato de time-stretch), principalmente nos números ("27 euros e 50", "2.750 reais") e na lista de ingressos.
2. **Com cortes:** as emendas novas são f04 → f06 ("…culinária catalã. | Começando pelo…"), f09 → f10 ("…foi necessário. | De ingresso…"), f12 → f14 ("…no hotel. | Somando tudo…") e f14 → f16 ("…2.750 reais. | Se você gostou…"). A do fim da f09 é a única dentro de uma gravação: ouvir se "necessário" termina inteiro.
3. **Original:** a emenda f02 → f04 ("…e até o Camp Nou. | Tudo isso sem deixar de comer…").
4. **Moedas e efeitos:** os mesmos da REV1, nos tempos da tabela. Na acelerada, os ingressos ficam a 1,1 s um do outro: a moeda da Sagrada Família fica muda pelo intervalo mínimo de 1,5 s do DS (como na original).
5. **Legenda × fala:** as palavras de alinhamento fraco são as da REV1 ("e", "ou", "à"); conferir "mais ou menos" (original 54,5 s e 67,3 s).

## Qual postar

Recomendação: **com cortes** (62,57 s). Fica a 2,6 s da meta, mantém a voz na velocidade em que o Diego gravou (que já é corrida) e tira só o que não é número nem dica, então cada segundo que sobra é útil, o que favorece retenção e salvamento. A **acelerada** é a escolha se 60 s for limite rígido, mas a 1,33× a fala pode soar apressada e as cenas ficam curtas (16 abaixo de 2 s). A **original** fica como referência completa (79,40 s).

## Pendências

1. **Cafés (€ 7,30 + € 6,00)** e **cotação** (€ 1 = R$ 6,0433): como na REV1 (`../rev1/QA_REV1.md`, Pendências 1 e 2).
2. **Versão sem placar:** sai da versão escolhida com `VARIANTE=<versão> VERSOES=sem python3 scripts/reel.py <passo>`, nos passos `render`, `master`, `quadros` e `conferir`, se o Diego pedir.
3. **Regra do `keen`** e **exceção do placar:** seguem em aberto para decisão geral do Diego (REV1, Decisões 9 e Pendência 3).
