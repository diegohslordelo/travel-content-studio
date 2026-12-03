# QA · Quanto custa Barcelona · REV1 (03/12/2026)

**Veredito: pronto para a escuta do Diego.** As duas versões (com e sem placar de dinheiro) estão montadas com as 16 gravações inteiras, na ordem do Drive, decupadas sem pausa e sem acelerar a voz. Imagem, legenda, mapas, valores e loudness foram conferidos nos quadros e nas medições abaixo. O Claude não ouve: a escuta (voz, cortes de palavra, efeitos e moedas) é do Diego, em "Conferir no ouvido".

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_barcelona-custo_rev1_com-placar.mp4` | **Com placar**: 1080 × 1920, 30 qps, H.264 + AAC 48 kHz, 82,73 s, −14,0 LUFS, pico −1,5 dBTP, 89,8 MB |
| `reel_barcelona-custo_rev1_sem-placar.mp4` | **Sem placar**: mesmo vídeo, com etiquetas de valor no lugar do placar e o total em letras grandes · 82,73 s, −14,0 LUFS, pico −1,5 dBTP, 89,8 MB |
| `*_previa.mp4` | Prévias leves (540 × 960, 15 MB) das duas versões |
| `capa_barcelona-custo_rev1.jpg` | Capa: o gancho completo ("QUANTO / CUSTA / BARCELONA?") sobre a Casa Batlló |
| `qa_frames/cenas_{com,sem}-placar.jpg` · `qa_frames/um_por_segundo_{com,sem}-placar.jpg` | Um quadro por cena · um quadro por segundo, das duas versões |
| `../legenda_post.md` | Legendas do Instagram, TikTok e Shorts |

**Arquivos no git sem LFS:** a cota do Git LFS da conta está esgotada (nota do Reel de custo de Madrid), então os `.mp4` desta revisão entram como arquivo comum (`rev1/.gitattributes`). Para isso o master é codificado em H.264 de 2 passagens com no máximo 92 MB por versão (≈ 8,6 Mbps; `scripts/reel.py`, `TAMANHO_MAX_MB`). O render sai do Remotion em CRF 14 (332 MB) e fica em `_tmp/`, fora do git. É uma exceção à regra do CLAUDE.md, 11 (vídeos no LFS) enquanto a cota não voltar.

## Pedido do Diego × como ficou

| Pedido (03/12/2026) | Como ficou |
|---|---|
| "Não quero que você remova nenhuma fala minha", gravações em ordem | As **16 gravações entram inteiras e na ordem do Drive** (`edicao.json`). Da gravação sai só o silêncio: o início 0,08 s antes da 1ª palavra, o fim no começo do silêncio depois da última e as pausas internas acima de 0,35 s (só a f02 tinha uma). Nenhuma palavra foi cortada e a voz não foi acelerada |
| "Decupe… bem corrido" | 81,13 s de voz sem buraco entre os blocos (o espaço entre eles é só o tom do quarto que sobra nas pontas de cada trecho) + 1,6 s de cauda para o CTA = **82,73 s**. Ficou mais longo que o roteiro, como o Diego previu ("é a vida") |
| Gancho na fonte de sempre, branco e mostarda, "QUANTO CUSTA BARCELONA", aparecendo aos poucos | Anton, x 72, linha a linha no instante da palavra: **QUANTO** (0,08 s) e **CUSTA** (0,48 s) em branco, 236 px; **BARCELONA?** (1,93 s) em âmbar #E0AE5C, 186 px (o maior que cabe em 872 px). Nada está na tela antes de ser dito. **Sem o `keen`** no fim do gancho (pedido do Diego, ver "Decisões") |
| Formato Narrado, legenda que acompanha a fala depois do gancho | A legenda começa no fim do gancho (4,77 s): grupo branco de 1 a 4 palavras, cada palavra fica âmbar quando é dita (alinhamento forçado palavra a palavra). Inter 800, 66 px, centro em x 540, y 1320, só a sombra nas letras |
| Imagens que ilustram o que ele fala | 29 cenas do vlog de Barcelona, cada uma escolhida pela coisa dita (tabela abaixo). Corte seco na palavra |
| Animação com fundo de Barcelona | Os dois mapas são cartões sobre uma imagem da cidade: o do trem sobre a **Plaça Reial**, o de Gràcia sobre a **Catedral de Barcelona** |
| "Dê tempo para as imagens" | Média de **2,85 s por cena**; 26 das 29 com 2 s ou mais. As 3 abaixo de 2 s estão nas listas rápidas da fala ("Sagrada Família, o Parque Güell e até…", "Sagrada Família 25 e Parque Güell 18"), em que cada coisa citada tem a sua imagem (ver "Decisões") |
| Duas versões: com placar só de dinheiro, somando, e sem placar | **Com placar:** o painel do Placar do DS V2 sem o tempo, só com o gasto por pessoa, somando a cada valor dito (€ 0,00 → 49,00 → 262,00 → 289,50 → 320,50 → 345,50 → 363,50 → 454,95), com a etiqueta do que entrou ao lado (+€49, +€213…) e a máquina de moeda; no total, o placar vai para o centro e cresce. **Sem placar:** a etiqueta do valor dito no mesmo lugar e o total em letras grandes ("€455 / POR PESSOA / ≈ R$ 2.750") |
| Hotel "Aparte Silver Hotel": mapa de Gràcia com os pontos turísticos e o centro, cores normais de mapa | O hotel é o **Aparthotel Silver** (Carrer de Bretón de los Herreros, 26, Vila de Gràcia). O mapa começa aproximado no hotel, com as ruas do bairro e o nome "GRÀCIA", e se afasta quando ele diz "afastado"; em "pontos turísticos" aparecem, ligados ao hotel por linha tracejada, o **Parque Güell**, a **Sagrada Família**, o **Centro** (Plaça de Catalunya) e o **Camp Nou**. Cores naturais dos tokens `color.map` (as mesmas do mapa do vídeo longo, DS V2 5.4) e ruas do OpenStreetMap |
| "Profissional, que não pareça feito por IA" | Edição de corte seco, sem efeito de catálogo, sem mosaico; animação só nos mapas, no placar e nas etiquetas, no ritmo da voz. Imagens sem tratamento de cor (só a conversão técnica HLG → SDR) e estabilizadas |

## Roteiro de cortes

| Tempo (s) | Dura | Fala | Imagem (vlog) | Na tela |
|---|---|---|---|---|
| 0,00–2,43 | 2,43 | Quanto custa passar 3 dias em Barcelona | Sagrada Família com a palmeira (26:12) | Gancho: QUANTO · CUSTA · BARCELONA? |
| 2,43–4,77 | 2,33 | e conhecer os principais pontos turísticos? | Fachada da Casa Batlló (21:30) | Gancho completo |
| 4,77–7,23 | 2,47 | Sabe onde muita gente erra ao visitar Barcelona? | Plaça de Catalunya com o povo andando (20:28) | Legenda |
| 7,23–9,57 | 2,33 | Acha que economizar significa deixar de conhecer | Casa Milà (La Pedrera) (22:47) | |
| 9,57–12,43 | 2,87 | os lugares mais famosos, mas a gente visitou a Sagrada | Teto da Sagrada Família por dentro (25:23) | |
| 12,43–14,03 | 1,60 | Família, o Parque Güell e até | O dragão do Parque Güell (31:49) | |
| 14,03–16,20 | 2,17 | o Camp Nou. Tudo isso sem deixar de conhecer | Bolas de Ouro no museu do Barça (1:26) | |
| 16,20–18,80 | 2,60 | o melhor da culinária de Barcelona. Tudo isso sem | Entrada da Boqueria (19:22) | |
| 18,80–21,30 | 2,50 | deixar de comer o melhor da culinária catalã. A | Pa amb tomàquet no Tapa Tapa (32:41) | |
| 21,30–24,37 | 3,07 | gente anotou tudo e eu vou te mostrar quanto ficou a nossa viagem para lá. | Barcelona vista de Montjuïc (3:38) | Com placar: o placar liga em "anotou" (€ 0,00) |
| 24,37–29,97 | 5,60 | Começando pelo deslocamento, a gente foi de Madrid até Barcelona de trem e cada passagem custou 49 euros. | Plaça Reial (15:49) de fundo | **Mapa da Espanha**: Madrid e Barcelona entram quando são ditas; a linha do trem se desenha de "Madrid" a "trem" · `swish` · TREM €49 |
| 29,97–32,27 | 2,30 | Na hospedagem nós optamos por ficar no bairro Gràcia, | Esquina da Casa Vicens, em Gràcia (11:35) | |
| 32,27–35,63 | 3,37 | que é um bairro mais residencial, e ficou 426 euros para o casal. | Fachada da Casa Vicens (11:38) | HOTEL €426 O CASAL (com placar: +€213 por pessoa) |
| 35,63–37,77 | 2,13 | De transporte na cidade, nós compramos o passe | Ônibus da TMB na Plaça de Catalunya (20:43) | |
| 37,77–41,33 | 3,57 | de metrô e ônibus de 72 horas por 27 euros e 50. | Os dois na saída do metrô Palau Reial (0:31) | PASSE 72 H €27,50 |
| 41,33–46,00 | 4,67 | O bairro que ficamos era um pouco mais afastado dos pontos turísticos, por isso que para gente foi necessário. | Catedral de Barcelona (13:50) de fundo | **Mapa de Gràcia**: hotel → afasta → Parque Güell, Sagrada Família, Centro, Camp Nou · `swish` |
| 46,00–49,07 | 3,07 | E olha que ainda assim andamos quase 20 km no primeiro dia. | A Marina atravessando a rua no Eixample (9:35) | |
| 49,07–51,20 | 2,13 | De ingresso compramos Camp Nou 31 | O Diego na sala de troféus do museu (1:31) | CAMP NOU €31 |
| 51,20–52,73 | 1,53 | euros, Sagrada Família 25 e | Torres da Sagrada Família de baixo (23:45) | SAGRADA FAMÍLIA €25 |
| 52,73–54,67 | 1,93 | Parque Güell 18. De alimentação | Banco de trencadís do Parque Güell (30:58) | PARQUE GÜELL €18 |
| 54,67–57,00 | 2,33 | a gente gastou aproximadamente 91 euros por | Patatas bravas no L'Anxoveta (10:36) | ALIMENTAÇÃO ≈ €91 (com placar: +€91,45) |
| 57,00–59,30 | 2,30 | pessoa, isso dá mais ou menos 30 euros por dia. | Tapas do Momo (16:32) | POR DIA ≈ €30 (não soma) |
| 59,30–62,43 | 3,13 | Para economizar aqui, a gente fez mercado para tomar café da manhã no hotel. | Fachada do Mercadona, a Marina acena (9:39) | |
| 62,43–64,87 | 2,43 | Durante o dia era comida de rua no meio dos passeios | Vitrine de churros da Xurreria Trébol (28:13) | |
| 64,87–67,53 | 2,67 | e à noite a gente se permitia gastar um pouco mais com jantar. | O Diego comendo pizza na Pizzeria Eden, à noite (23:18) | |
| 67,53–72,87 | 5,33 | Somando tudo, ficou 455 euros por pessoa, mais ou menos 2.750 reais. | Praia da Barceloneta (7:33) | **Total** no tempo da fala · `impacto` em "455" |
| 72,87–75,53 | 2,67 | Você não precisa escolher entre viajar pra Barcelona e economizar, | Vitrais e órgão da Sagrada Família (25:30) | Placar desliga |
| 75,53–78,37 | 2,83 | você só precisa saber onde vale a pena gastar o seu dinheiro. | Arc de Triomf (9:25) | |
| 78,37–82,73 | 4,37 | Se você gostou, já salva esse vídeo para sua próxima viagem. | Cascada do Parc de la Ciutadella (8:47) | **CTA (DS V2)**: placa pequena (tamanho M) SALVA ESSE VÍDEO / PRÓXIMA VIAGEM → · `clack` |

Minutagem do vlog = tempo no master de Barcelona (`fonte/master/master_bcn.mov`). Detalhes de cada plano (entrada exata, foco do recorte, aproximação) em `../cenas.json`.

## Decisões e exceções desta revisão

1. **DS no meio do Reel (só na versão com placar):** pela regra de 28/10/2026 o DS entra só no CTA; o placar de dinheiro é **pedido explícito do Diego** para esta peça e segue o Placar do DS V2 (2.5: grafite, amarelo, Barlow Condensed 700 a 56 px, giro dos dígitos em 80 ms, flash amarelo 300, zona x 72 · y 256) sem o tempo. Exceção deste Reel, não regra global. A versão sem placar fica 100% na linguagem do formato até o CTA.
2. **Etiqueta "+€213" no hotel (com placar):** a fala diz "426 euros para o casal", mas o placar soma por pessoa (o total da fala, 455, é por pessoa). A etiqueta mostra "+€213 · POR PESSOA" para a soma fazer sentido; é o único número na tela que a fala não diz com essas palavras (`docs/FORMATOS_REELS.md`, 6). O mesmo vale para "+€91,45" (a fala diz "aproximadamente 91") e para o placar em € 454,95 (a fala arredonda para 455). Na versão sem placar, as etiquetas repetem exatamente a fala ("€426 O CASAL", "≈ €91", "€455").
3. **Mapas:** o vlog não tem imagem do trem nem do quarto do hotel, por isso os mapas. Os nomes nos mapas (Madrid, Barcelona, Aparthotel Silver, Gràcia, Parque Güell, Sagrada Família, Centro, Camp Nou) e a escala "1 km" são cartografia, não texto de tela; nenhuma distância em número aparece (a fala não diz). Em linha reta, o hotel fica a 1,37 km do Parque Güell, 1,95 km da Sagrada Família, 2,31 km da Plaça de Catalunya e 3,34 km do Camp Nou. Fontes: Natural Earth (domínio público) e © OpenStreetMap (ODbL, crédito no canto do mapa). As ruas do bairro vieram da API do OSM porque os espelhos do Overpass estavam fora do ar (`scripts/mapas.py`).
4. **Nome do hotel:** o Diego disse "Aparte Silver Hotel"; o nome no mapa é o oficial, **Aparthotel Silver**.
5. **Cenas curtas nas listas:** "o Parque Güell" (1,60 s), "Sagrada Família 25" (1,53 s) e "Parque Güell 18" (1,93 s) ficam abaixo dos 2 s porque a fala cita três coisas em sequência e cada uma tem a sua imagem; esticar uma imagem cobriria a palavra da seguinte. Os mapas (5,60 e 4,67 s), o total (5,33 s) e o CTA (4,37 s) passam de 3 s porque a animação acompanha a fala inteira.
6. **Blocos 03 e 04 quase iguais** ("Tudo isso sem deixar de conhecer o melhor da culinária de Barcelona" / "…de comer o melhor da culinária catalã"): entram os dois, como o Diego pediu. Ganharam imagens diferentes (Boqueria e pa amb tomàquet) para a repetição soar intencional. Se na escuta parecer erro de gravação, é o primeiro corte a considerar (−2,6 s).
7. **Planos com movimento aceitos:** a saída do metrô Palau Reial (selfie dos dois, a única imagem de metrô do vlog), o Mercadona (a câmera desce da fachada e a Marina acena) e a Marina andando (câmera acompanhando) têm movimento de câmera, não tremor. Os três trocados nesta revisão: Camp Nou (entrada em 1:26,3, sem a mão na frente da lente e com 1/3 do movimento), Montjuïc (o plano acabava 0,04 s antes da fala) e vitrais da Sagrada Família (havia um corte para o teto nos 3 últimos quadros, que a lista de cortes do vlog não pegou).
8. **"Quase 20 km":** é a fala de hoje; o registro do vlog diz "uns 18 km" no dia 1. Está coerente ("quase 20") e a tela não mostra o número.
9. **Sem o `keen`:** o Diego pediu, em 03/12/2026, "se você tiver colocado o efeito Kim, não coloque, tire ele". O som foi tirado deste Reel (o resto da trilha de efeitos ficou idêntico, conferido no sinal). A regra de 01/11/2026 (CLAUDE.md, 12: `keen` "em todo vídeo") não foi alterada; vale como exceção deste Reel até o Diego dizer se muda para todos.
10. **Placa do CTA no tamanho M:** o DS V2 (2.7) define o CTA "botão" como placa pequena. No tamanho G, "PRÓXIMA VIAGEM" deixava a placa com 911 px (x 72–983), acima da largura máxima de 872 px (2.1) e 39 px fora da zona segura (x 944): a estimativa de largura do componente subestima M, A e V. No tamanho M (75%, DS 2.8) ela tem 683 px (x 72–755) e 148 px de altura. Fica registrado para o componente `Placa`: a estimativa de largura do texto falha com letras largas. Só os quadros do CTA (2340 a 2481) foram renderizados de novo e emendados ao render inteiro; o quadro da emenda é igual ao original (diferença média 0,48 de 255, ruído de codificação). Um `reel.py render` do zero dá o mesmo resultado.
11. **"≈" desenhado:** Anton, Inter e Barlow Condensed (subconjunto latino) não têm o glifo "≈"; ele é desenhado em vetor na cor e no peso do texto.

## Medido no vídeo final (`scripts/reel.py conferir`)

| Ponto | Com placar | Sem placar |
|---|---|---|
| Duração e formato | 82,73 s · H.264 1080 × 1920 30 qps · AAC 48 kHz | 82,73 s · igual |
| Loudness | −14,0 LUFS · pico −1,5 dBTP | −14,0 LUFS · pico −1,5 dBTP |
| Cenas | 29 · menor 1,53 s, maior 5,60 s, média 2,85 s | igual |
| Cortes no quadro da cena | 27 de 28 no quadro exato (±0,05 s); o 28º (La Pedrera → teto da Sagrada, 9,57 s) existe, conferido no quadro, mas o detector não o pega porque os tons das duas imagens são parecidos | igual |
| Legendas | 92 grupos, 1 linha cada; a maior tem 798 px (limite de 800 px) | igual |
| Estabilização | Tremor medido em cada plano (`_tmp/broll.json`); a janela 9:16 compensa o balanço da mão dentro da margem do 4K | igual |
| Sem tratamento de imagem | Só a conversão técnica HLG → SDR (Reinhard, npl 203) e o enquadramento; sem grade, grão, tom ou degradê | igual |

## Conferir no ouvido (o Claude não ouve)

1. **Emendas da voz:** as 16 gravações coladas sem pausa. Ouvir se alguma emenda corta respiração no meio ou soa abrupta, principalmente f02 (a única com pausa interna cortada, em "visitar Barcelona? | Acha que").
2. **Nível entre blocos:** cada bloco foi igualado pelo RMS da fala. Ouvir se algum bloco soa mais perto ou mais longe do microfone.
3. **Efeitos:** `swish` na entrada de cada mapa (24,4 e 41,3 s, −6 dB da voz), `impacto` no "455" (68,47 s, −4 dB), `clack` da placa no CTA (−6 dB). Volumes de trabalho da `REFERENCIA_EDICAO_FORMATOS.md`, 4.1; calibrar com a música do app.
4. **Moedas (só com placar):** a máquina de moeda (`PD_moeda_v1.wav`, sintetizada, ninguém ouviu) toca em 28,68 · 33,85 · 39,87 · 50,65 · 53,32 · 55,99 s, a −10 dB da voz. A da Sagrada Família (52,13 s) fica muda pelo intervalo mínimo de 1,5 s do DS. Ouvir se as moedas atrapalham a fala na sequência dos ingressos.
5. **Legenda × fala:** 16 das 293 palavras tiveram alinhamento fraco (quase todas "e", "ou", "à"); conferir se alguma palavra acende fora de tempo, principalmente "ou" em "mais ou menos" (57,9 e 70,6 s).

## Com ou sem placar

Recomendação: **com placar**. O número subindo a cada gasto dá motivo para assistir até o fim (o total se forma na tela) e é o que diferencia a série visualmente. A versão sem placar é mais limpa e fica 100% no formato até o CTA; serve de teste A/B num bloco futuro da série, mudando só essa variável (referência de conteúdo, 8.3).

## Pendências

1. **Cafés (€ 7,30 + € 6,00):** o total supõe que são do casal (÷ 2). Se foram por pessoa, a alimentação vai a € 98,10 e o total a € 461,60, e a fala ("91 euros", "455 euros") deixa de bater (`../ROTEIRO.md`, seção 2, item 3).
2. **Cotação:** € 1 = R$ 6,0433 (PTAX de 09/03/2026, época da viagem). O Reel de Madrid usou a cotação do dia + IOF; a série segue com dois critérios até o Diego decidir (`../ROTEIRO.md`, seção 6).
3. **Exceção do placar** (item 1 de "Decisões"): se o Diego quiser o placar de dinheiro nos próximos Reels de custo, vale registrar como decisão geral no CLAUDE.md (seção 6) ou como variante do Placar no DS (governança, a pedido dele).
