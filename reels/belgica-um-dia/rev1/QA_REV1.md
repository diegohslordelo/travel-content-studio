# QA · REV1 · "Se você só tem um dia na Bélgica" (narrado)

**Entrega:** `rev1/reel_belgica-um-dia_rev1.mp4` (1080 × 1920, 30 qps, 53,0 s, −14,1 LUFS, pico −1,4 dBTP), prévia leve `rev1/reel_belgica-um-dia_rev1_previa.mp4` e capa `rev1/capa_belgica-um-dia_rev1.jpg` (o gancho completo). Sem música: o Diego coloca no app.

> **Os .mp4 não estão no git:** o push com Git LFS foi recusado em 17/12/2026 ("This repository exceeded its LFS budget"). O vídeo foi entregue direto na conversa. Para versionar, o dono da conta precisa aumentar a cota de LFS no GitHub; depois é só `git add` dos dois .mp4 desta pasta.

**Formato:** Narrado (Trello, formato 04). A voz é a que o Diego gravou no quarto (pasta "Um dia" do Drive, 13 arquivos) e as imagens são da viagem: Bruxelas em 15/03/2026 e Bruges em 16/03/2026. O padrão de edição é o de 19/11/2026 (CLAUDE.md, 12). O DS V2 entra só no CTA (CLAUDE.md, 6).

## 1. A voz: do jeito que o Diego gravou

- As 13 gravações entram **na ordem numérica dos arquivos** ("Praça Ernesto Lebram", "… 2" a "… 13"), que é a ordem que o Diego mandou ("está na ordem, eu mudei mesmo").
- **Nenhuma palavra foi cortada.** Nenhum bloco tem pausa interna acima de 0,11 s, então nada foi cortado dentro das falas. Só saiu o silêncio das pontas de cada arquivo: entrada 0,05 s antes da voz e saída 0,10 s depois. No gancho a saída é 0,15 s depois, para o pico do `keen` cair no corte. A voz não foi acelerada.
- **Texto das legendas** é o que foi falado (Whisper large-v3), com a grafia certa dos nomes (tabela abaixo). O alinhamento é forçado palavra a palavra (wav2vec2): 218 palavras, sendo 11 com confiança baixa, todas palavras curtas ("e", "o", "que", "é"). O tempo dessas onze foi conferido pelos vizinhos.

| Fala | O Whisper ouviu | Na legenda | Por quê |
|---|---|---|---|
| 4 | "brujas" | **Bruges** | É a mesma cidade da fala 6 ("Bruges"). Ele falou à espanhola |
| 8 | "Shellbert" | **Chez Albert** | Casa de waffle em Bruges. O letreiro aparece no vídeo (IMG_2432) |
| 9 | "Fritz Bar" | **Fritbar** | O nome da casa (Katelijnestraat 3, Bruges). Confirmado pelo GPS dos clipes (51,2037; 3,2246) e pela fala do acervo (IMG_2634: "Tá aí, frit bar") |
| 11 | "Mannequin Peace" | **Manneken Pis** | Grafia oficial |
| 2 | "Grand Place" | **Grand-Place** | Grafia oficial em francês |

## 2. Erros procurados

| # | Ponto | Resultado |
|---|---|---|
| 1 | **"Custa 18 euros"** | **Confirmado pelo acervo.** A máquina da SNCB na Bruxelles-Central (IMG_2417, 16/03/2026, 09h44) mostra 2 adultos, Bruxelles-Central → Brugge, ida, **36,00 €**, e a volta Brugge → Bruxelles-Central também 36,00 € (total 72,00 €). Isso dá **18 € por pessoa, por trecho** (tarifa Standard, adulto de 26 a 64 anos). O recorte do vídeo mostra o trajeto e deixa a coluna de preço fora, para ninguém ler "36 €" enquanto o Diego diz "18". Na legenda do post, o valor está escrito como "por pessoa, por trecho" |
| 2 | **"dura só 1 hora"** | Correto, arredondado. A SNCB dá média de 1h04, e os diretos mais rápidos levam cerca de 1h00 (belgiantrain.be e thetrainline.com, consulta em 17/12/2026) |
| 3 | **"a Marketplace"** | O Diego falou "Marketplace". O nome da praça é **Markt** (Grote Markt). A legenda segue a fala, porque legenda diferente da voz é erro. Se ele quiser "Markt", precisa regravar só a fala 7 |
| 4 | "Em 20 minutos você está a pé" | Plausível: da estação de Bruges ao Markt são cerca de 1,5 km a pé. O tempo não foi medido no acervo |
| 5 | "fica só 5 minutos andando" | Plausível: o Manneken Pis fica a cerca de 300 m da Grand-Place |
| 6 | "a melhor batata frita que comi na vida" e "o melhor waffle do mundo" | Opinião do Diego, dita como opinião. Ok |
| 7 | Ordem da fala 2 | A fala 2 (a noite na Grand-Place) vem logo depois do gancho, como o Diego gravou e ordenou. Ficou assim |
| 8 | Contexto verdadeiro (CLAUDE.md, 9) | Nenhuma imagem afirma o que não aconteceu. O jardim do Mont des Arts (IMG_2265) ilustra "dorme perto da Estação Central" porque fica a cerca de 300 m dela. Não é o hotel. O trem (IMG_4244) aparece duas vezes, com trechos diferentes, para a ida e a volta. O acervo não diz se o plano é da ida ou da volta |
| 9 | Plano da Grand-Place à noite borrado | Corrigido antes da entrega. IMG_2411 gira e borra depois de 2,3 s (nitidez medida quadro a quadro). Ficou só o trecho nítido (0–1,8 s). Em "mais bonitas do mundo… a Grand-Place" entra a panorâmica de dia (IMG_2190), que chega no Hôtel de Ville. Não há outro plano nítido da praça à noite: os verticais de 16/03 às 20h36–20h54 são selfies tremidas ou de outra praça |

## 3. Imagens: uma do acervo para cada coisa dita

23 cenas. A menor tem 1,47 s, a maior 3,07 s, e a média é 2,30 s. Todas foram estabilizadas, com **0 px de tremor restante**. As imagens estão sem tratamento de cor: só a conversão técnica HLG → SDR (Reinhard, npl 203), o recorte 9:16 e a aproximação lenta.

| Tempo | Fala | Imagem |
|---|---|---|
| 0,00 | gancho | Hôtel de Ville, Grand-Place de dia (IMG_2191) |
| 3,03 | "aproveita a noite… uma das praças" | Grand-Place iluminada (IMG_2411) |
| 4,87 | "mais bonitas do mundo… a Grand-Place" | Panorâmica até o Hôtel de Ville (IMG_2190) |
| 7,77 | "Eu passei um dia lá" | Maison du Roi (IMG_2213) |
| 9,77 | "se eu tivesse só esse dia…" | Galeries Royales Saint-Hubert (IMG_2245) |
| 11,87 | "O dia é de Bruges" | Barco no canal com o Belfort, entrada em **chicote** (troca de cidade) com `PDX_swish` (IMG_4128) |
| 14,60 | "dorme em Bruxelas, perto da Estação Central" | Mont des Arts (IMG_2265) |
| 17,20 | "Passo 2. Pegue um trem para Bruges." | Máquina da SNCB: Bruxelles-Central → Brugge (IMG_2417) |
| 19,20 | "Custa 18 euros e dura só 1 hora" | Janela do trem (IMG_4244) |
| 21,20 | "passo 3 é aproveitar a cidade. Em 20 minutos" | Canal no parque, a caminho do centro (IMG_2422) |
| 23,73 | "a pé da principal praça… a Marketplace" | Casas coloridas do Markt (IMG_2448) |
| 26,67 | "o melhor waffle do mundo" | Waffle com a bandeira (IMG_2431) |
| 28,63 | "no Chez Albert" | Fachada com o letreiro (IMG_2432). **1,47 s**, de propósito: o letreiro entra quando o nome é dito |
| 30,10 | "a melhor batata frita… no Fritbar" | O prato da Fritbar (IMG_2612) |
| 32,73 | "você vai se perder nos canais" | Canal estreito (IMG_4133) |
| 34,93 | "medieval… conto de fadas" | Minnewater e o castelinho (IMG_4218) |
| 37,27 | "e voltar para a capital no final de tarde" | Trem (IMG_4244, outro trecho) |
| 39,07 | "a estátua do menino mais famoso" | Nicho do Manneken Pis (IMG_2254) |
| 41,23 | "o Manneken Pis, fica só 5 minutos" | Manneken Pis de perto (IMG_2253) |
| 43,67 | "Ou seja, se organizar direitinho" | Canal com a torre da Onze-Lieve-Vrouwekerk (IMG_4131) |
| 45,70 | "o máximo proveito do seu dia na Bélgica" | Belfort (IMG_2440) |
| 47,87 | "Se você gosta de dicas de viagem" | Barco no canal (IMG_2591) |
| 49,93 | "segue esse perfil…" (CTA) | Rozenhoedkaai com a placa do DS (IMG_2490) |

**Animação:** o marcador **PASSO 1 · PASSO 2 · PASSO 3 · POR FIM** entra quando o Diego diz o passo e fica até o seguinte (14,6–39,1 s). É Anton 96 px em x 72, topo 300, com o número em âmbar, ou seja, a linguagem do formato e não do DS. Deixa visível em que parte do passo a passo a pessoa está, o que ajuda a retenção. É a única animação além do chicote: o resto é corte seco na palavra.

## 4. Conformidade

- **Gancho** (estilo Grand-Place): "SE VOCÊ SÓ TEM / UM DIA NA BÉLGICA, / NÃO PASSE ELE / EM BRUXELAS." em Anton, linha a linha na fala, com "EM BRUXELAS." em âmbar. Larguras de 829, 862, 818 e 846 px (≤ 872).
- **`keen`** no fim do gancho, com o pico no corte (3,03 s), a −6 dB da voz. **`PDX_swish`** no chicote, a −6 dB.
- **Legenda que acende** palavra a palavra: Inter 800, 66 px, centrada em x 540, y 1320. São 67 grupos; o maior tem 756 px (limite 800). Sem degradê e sem caixa: só a sombra nas letras.
- **CTA (DS V2):** placa "SEGUE O PERFIL → @PRIMEIRODIAEM" com Chegada e clack, entrando em "segue" (49,9 s). A fala 13 pede para seguir o perfil, então o CTA é único.
- **Master:** −14,1 LUFS integrados, pico −1,4 dBTP (DS V2, 4.6).
- **Cortes:** 21 de 22 caem no quadro da cena (±0,05 s). O 22º é o chicote, que é um movimento e não um corte seco, por isso o detector não o pega como corte.

## 5. Para o Diego ouvir (o Claude não escuta áudio)

1. Volume do `keen` (3,0 s) e do `swish` (11,7 s): os dois estão a −6 dB da voz, valor de trabalho a calibrar.
2. Nível da voz entre os blocos: foi igualado pelo RMS da fala. Ouça se algum bloco ficou mais alto ou mais baixo.
3. As emendas entre os blocos. O espaço entre eles é o tom do quarto que sobra nas pontas (cerca de 0,15 s). Ouça se alguma emenda ficou seca demais.
4. O clack da placa no CTA.

## 6. Pendências

- **"Marketplace" × Markt** (item 2.3): decisão do Diego.
- Composição: `design-system/remotion/src/belgica/ReelBelgica.tsx` (o `ReelDisney` mais o marcador de passos). O `ReelDisney`, as fontes Anton e Inter e o `package.json` vieram do branch `claude/new-session-a5toxu` (Reel da Disney), que ainda não está na `main`.
- Para refazer: rode de dentro de `reels/belgica-um-dia/` os scripts de `scripts/reel.py`, na ordem do docstring. Os clipes ficam em `fonte/clipes/` (fora do git). Os IDs do Drive estão em `ids_drive.tsv` (clipes) e em `edicao.json` (voz).
