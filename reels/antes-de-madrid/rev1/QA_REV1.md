# QA · REV1 · Reel "Esse é o vídeo que eu queria ter visto antes de viajar para Madrid"

**Formato:** Narrado (Trello, formato 04). A voz é a do Diego, gravada no quarto (12 gravações da pasta "Antes de madrid" no Drive), sobre imagens da viagem (Madrid, 19 a 21/03/2026), quatro fotos da internet e seis animações do formato.
**Ordem:** a dos arquivos 1 a 12, que é a ordem oficial (Diego, 10/12/2026).
**Gancho:** "Esse é o vídeo que eu queria ter visto antes de viajar para Madrid", em letras garrafais, linha a linha no tempo da fala, com ANTES em âmbar. Fica sobre a Plaza Mayor no 1º dia, de céu azul (IMG_3646, 19/03, 16h11; pedido do Diego).

**Entrega:** `reel_antes-de-madrid_rev1.mp4` (+ `_previa`, capa, `qa_frames/`). Medições em `_tmp/conferir.json`.

| Item | Valor |
|---|---|
| Duração | 65,42 s |
| Formato | 1080 × 1920, **24 qps** |
| Loudness | −14,1 LUFS |
| Pico | −1,4 dBTP |
| Áudio | voz e efeitos, sem música (o Diego põe a música no app) |

## 1. Voz

- **Limpeza:** `scripts/limpar_voz.py 30 2 0.5` faz desreverberação WPE e redução de ruído a 50%, com os mesmos parâmetros do Reel do hambúrguer (gravado no mesmo quarto).
- **Decupagem só entre as gravações** (pedido do Diego, 10/12/2026: "decupe somente entre uma e outra"). Cada gravação entra inteira, com as pausas e os respiros como foram gravados.
  - Sai apenas o silêncio antes da 1ª palavra (fica uma folga de 35 ms) e depois da última.
  - Junção com cruzamento de 8 ms.
  - 76,53 s de gravação viraram 63,83 s de voz, mais 1,6 s de cauda para a placa. A voz nunca foi acelerada.
- **Transcrição:** faster-whisper large-v3, conferido com o wav2vec2 PT e, onde os dois discordam, com a pontuação do alinhamento forçado. Detalhes em `../edicao.json`.

**Conferir no ouvido** (continua sendo transcrição automática):

| Fala | Dúvida | Na legenda |
|---|---|---|
| f02 | "em uma das" ou "e é uma das" | "e é uma das" |
| f03 | O Whisper perdeu o "às 6" | "é de 4 às 6 da tarde" |
| f06 | "Ah, e uma dica extra" | "Ah, uma dica extra" (sem o "e") |
| f08 | "e sem pagar" | "sem pagar" |
| f09 | "mata do roteiro" ou "marca do roteiro" | "mata do roteiro" |
| f10 | um "né?" de 60 ms | fora da legenda |
| f12 | "gastou o dinheiro", "manda para" | como está |

## 2. Imagem

**Acervo primeiro** (pedido do Diego depois da 1ª montagem, 10/12/2026: "priorize os takes que eu tenho gravado do acervo"). São 23 planos do acervo, 4 fotos da internet e 6 animações.

- **El Tigre e as tapas vêm do acervo.** São os takes de 20h38 a 20h47 da 1ª noite (IMG_3785 a IMG_3797): o bar lotado com a cabeça de javali, as cervejas, a mesa, as croquetas, as bravas, o frango e o jamón.
  - No IMG_3807, às 22h49, o Diego conta que acabaram de sair do El Tigre e que gravou o bar ("esse aí que eu gravei").
  - O GPS dos takes fica a cerca de 100 m do endereço (Calle de las Infantas, 30).
  - **A confirmar com o Diego:** que esses takes são mesmo do El Tigre.
- **Da internet**, só o que o acervo não tem. São todas do Wikimedia Commons, com crédito na legenda do post:

| Cena | Foto | Por que não vem do acervo |
|---|---|---|
| "O ingresso normal custa 18 euros" | Sala do Trono (José Luis Filpo Cabana, CC BY 3.0) | Eles não entraram (IMG_3727: "não compramos a visitação") |
| "latino-americanos com passaporte" | Passaporte brasileiro (Brunolima17, CC BY-SA 4.0) | Não há passaporte no acervo |
| "o famoso menu del día" | Lousa de menu del día (Centenoyespelta, CC BY-SA 4.0) | Não há lousa no acervo. **Ilustrativa:** é de um bar de Vitoria-Gasteiz, e a marca do bar aparece no alto |
| "tortilha" | Tortilla de patatas (HuevosRotos1991, CC0) | É a única comida citada que não foi filmada no El Tigre. Ilustrativa |

- **Animações** (fundo escuro do formato com uma foto do acervo a 35%):
  - "€ 18" riscado e GRÁTIS;
  - o cardápio do menu del día, item a item na palavra;
  - "€ 12 A € 15";
  - DICA EXTRA / ANTES DAS 14:30;
  - TAPAS € 0;
  - o resumo das 3 dicas, em que as duas que dependem do dia acendem na palavra "duas".
- **Faixa da semana:** os dias acendem quando são ditos: SEG→QUI no palácio, SEG→SEX no menu, SÁB e DOM no "final de semana".
- **Saíram por imagem instável ou ruim** (CLAUDE.md, 12):
  - IMG_4166 e IMG_3727 eram selfies com o Diego falando, o que deixaria a boca mexendo sem som;
  - IMG_3807 é uma selfie noturna tremida;
  - IMG_3630 tem uma panorâmica rápida demais atrás da placa;
  - IMG_4173 depois de 1,3 s tem a cabeça da Marina desfocada na frente da lente.
- **24 qps:** todo o acervo usado é 24 qps. A 30 qps, um quadro em cada 5 se repetiria e as panorâmicas trepidariam (medido: até 23 px por quadro de trepidação no IMG_3630). É uma decisão técnica deste Reel; o FPS de produção continua em aberto (CLAUDE.md, 14, Pendência 5).
- **Estabilização:**
  - A trepidação restante na tela é de no máximo 1,04 px por quadro.
  - No palácio de longe (IMG_3720, aproximado 1,5×), sobram 4 px da fonte (≈ 5 px na tela) por falta de margem.
  - Os planos do palácio foram aproximados (1,3× a 1,5×) para o palácio ocupar a tela, em vez de ficar pequeno sob o céu.
- **Sem tratamento de cor:** só a conversão técnica HLG → SDR (Reinhard, npl 203), o recorte, a estabilização e a aproximação lenta.
- **Cortes:** os 32 cortes caem no quadro da cena. Três entradas de dica usam chicote (troca de assunto); o resto é corte seco na palavra.
- **Duração das cenas:** de 0,71 s a 3,71 s, média de 1,98 s.
  - Curtas de propósito: a lista de comidas (0,71 s a 1,38 s, uma por palavra).
  - Passam de 3 s, sempre com algo entrando na palavra: o cardápio (3,71 s, um item a cada 0,5–0,9 s) e o resumo (3,33 s).
  - O último plano tem 3,12 s porque inclui a cauda da placa.

## 3. Texto na tela

- **Legenda:** grupos de 1 a 4 palavras, branca, e cada palavra fica âmbar quando é dita (alinhamento forçado). O maior grupo tem 742 px, dentro do limite de 800 px. Centro em x 540, y 1320. Sem degradê e sem caixa: só a sombra nas letras.
- **Rótulos** (só o que está na fala), em Anton, centrados, entrando na palavra: 3 DICAS, ECONOMIZAR, DICA 1/2/3, PALÁCIO REAL, € 18, LATINO-AMERICANOS, ENTRADA GRÁTIS, OUT A MAR, 16H – 18H, ABR A SET, 17H – 19H, ALMOÇO, CROQUETE, PAPAS BRAVAS, TORTILHA, FRANGO.
- **"duas e meia"** aparece como 14:30.

## 4. Som

| Momento | Som | Volume |
|---|---|---|
| Fim do gancho (pico no corte, 3,00 s) | `keen` | −6 dB da voz |
| Chicote para as dicas 1, 2 e 3 | `PDX_swish` | −6 dB |
| GRÁTIS e € 0 em tela cheia | `PDX_impacto` | −4 dB |
| Entra a lousa do menu del día | `PDX_pagina` | −8 dB |
| Virada "Mas tem um detalhe" (termina no corte) | `PDX_riser` | −6 dB |
| Placa do CTA | `clack` (DS) | −6 dB |

São volumes de trabalho (REFERENCIA_EDICAO_FORMATOS, 4.1). Há no máximo um efeito a cada 1,5 s. A calibração depende da escuta do Diego.

## 5. DS V2

O DS aparece só no CTA: a placa "SALVA PRA VIAGEM / @PRIMEIRODIAEM" com o módulo de seta, a Chegada no "salva" e o clack (CLAUDE.md, 6), como no Reel do hambúrguer. Antes disso, valem as fontes e cores do formato (Anton, Inter 800, âmbar #E0AE5C).

A narração pede duas coisas ("salva" e "manda para quem vai viajar com você"). A placa leva só o verbo principal, porque a referência de conteúdo (3.4) pede 1 CTA por peça.

## 6. Fatos a conferir

1. **"Quando eu fui: final de semana" não bate com o acervo.** Este é o ponto mais importante: contexto verdadeiro (CLAUDE.md, 9).
   - Pelo acervo, Madrid foi de **quinta (19/03) a sábado (21/03)**.
   - O Palácio Real foi na **quinta, às 17h11** (IMG_3727). É dia e faixa da gratuidade (16h–18h de outubro a março), mas provavelmente depois do último acesso, que é de 60 a 75 min antes do fechamento (página do Patrimonio Nacional).
   - O almoço da quinta foi por volta das 15h (IMG_3620, 15h14), depois das 14h30.
   - O vídeo segue a sua narração, que é a ordem oficial. Se quiser deixar a fala fiel ao que aconteceu, dá para regravar só a f10 (por exemplo, citando que chegou ao palácio depois do último acesso). Os horários do acervo são os do arquivo: confirme antes.
2. **Ingresso de € 18:** bate com o que você diz no IMG_3727.
3. **Gratuidade:** a página oficial fala em "latino-americanos"; o Brasil entra nesse grupo, mas não é citado nominalmente. Horários: 16h–18h (outubro a março) e 17h–19h (abril a setembro), de segunda a quinta.
4. **Menu del día entre € 12 e € 15:** é a média dos guias de 2026. A lousa da imagem mostra € 12,50, mas é de Vitoria-Gasteiz.

## 7. Pendências para o Diego

1. Ouvir a voz inteira, as junções entre as gravações e os pontos da tabela da seção 1. O Claude não escuta áudio; essa validação é sua.
2. Decidir o item 1 da seção 6: manter a fala ou regravar a f10.
3. Confirmar que os takes de 20h38–20h47 são do El Tigre.
4. Conferir a legenda do post (`../legenda_post.md`).
