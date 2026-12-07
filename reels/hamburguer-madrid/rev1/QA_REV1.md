# QA · REV1 · Reel do hambúrguer (Hundred Burgers, Madrid)

**Formato:** Narrado (Trello, formato 04). Voz do Diego gravada no quarto (06/12/2026) sobre imagens da visita (20/03/2026).
**Gancho:** "Provei o melhor hambúrguer do mundo em Madrid e esse é o meu veredito", em letras garrafais, linha a linha, com VEREDITO. em âmbar, sobre o Singular (IMG_3977; pedido do Diego, 07/12/2026).
**Duas versões** (pedido do Diego, 07/12/2026):

| Versão | Arquivo | O que muda |
|---|---|---|
| A | `reel_hamburguer-madrid_rev1_A.mp4` (+ `_previa`, capa, `qa_frames_A/`) | Tudo recortado em 9:16 do vídeo horizontal |
| B | `reel_hamburguer-madrid_rev1_B.mp4` (+ `_previa`, capa, `qa_frames_B/`) | Os 9 planos só de comida entram inteiros, na horizontal "em pé" (girados 90° no sentido horário: quem vira o celular para a esquerda vê a imagem certa); o resto igual à A |

Nas duas: 47,43 s · 1080 × 1920 · 30 qps · −14,0 LUFS · pico −1,4 dBTP · voz e efeitos, sem música (o Diego põe a música no app).

## 1. Voz

- **Eco do quarto:** desreverberação WPE + redução de ruído a 50% (`scripts/limpar_voz.py 30 2 0.5`). A cauda do eco ficou 20,9 dB abaixo da voz (antes 17,8 dB) e o piso caiu de −57,5 para −62,1 dBFS. Uma limpeza mais forte começava a mexer no timbre e ficou de fora para não robotizar. **Validação auditiva pendente (Diego):** o Claude não escuta áudio.
- **Decupagem:** 60,98 s de gravação viraram 45,83 s de voz. Todo silêncio entre os takes e dentro deles foi cortado (35 ms antes e 45 ms depois da palavra; respiros de no máximo 60 ms), com cruzamento de 8 ms. A voz nunca foi acelerada.

**Conferir no ouvido** (transcrição automática):

| Fala | Ouvi como | Na legenda |
|---|---|---|
| f02 | "The 100" | "The Hundred" |
| f03 | "chegam com o horário marcado" (o alinhador leu "tinham um") | "chegam com o horário marcado" |
| f03 | "7h40" e "9h" | "19:40" e "21h" (pedido do Diego, 07/12/2026) |
| f05 | "cargo chefe" | "carro-chefe" |
| f10 | "restamos" | "gastamos" |

## 2. Imagem

**Montagem refeita a pedido do Diego (07/12/2026):** "tem muito da gente comendo, zoom aleatório na nossa cara, prefiro que substitua com imagens da internet do que usar essas imagens ruins".

- **Saíram:** 8 cenas de rosto em close (selfie na porta, selfie da mesa às 21h, a Marina atrás da notícia, o Diego mordendo, pensando e dando a opinião, a Marina em "nós gastamos", o Diego no CTA).
- **Ficou:** só a reação da Marina em "a gente esperava mais" (IMG_3983), mais aberta (o quadro inteiro na altura) e sem aproximação.
- **O que entrou no lugar:**

| Fala | Antes | Agora |
|---|---|---|
| "tem um hambúrguer que foi eleito..." | Marina com o hambúrguer atrás do cartão | Notícia em tela cheia, no fundo escuro do formato |
| "nós chegamos às 19:40 sem reserva" | Selfie dos dois | A praça em frente, na chuva (IMG_3962, 19h42), com 19:40 |
| "e conseguimos o horário para as 21h" | Selfie do Diego | Animação: 19:40 sobe riscado e 21H entra em âmbar na palavra |
| "a famosa dry aged" (desde "60") | Close da carne | Câmara de maturação, foto da internet (ilustrativa, não é a da Hundred): Filipe Fortes, CC BY-SA 2.0, Wikimedia Commons |
| "o hambúrguer é muito bom" | Diego mordendo | O cheddar escorrendo do Johnny Drama, de perto (IMG_3978) |
| "como tudo na vida, a expectativa pesa" | Diego olhando o hambúrguer | O Singular sozinho no prato (quadro parado do IMG_3976, aproximação lenta), com EXPECTATIVA |
| "Na minha opinião" | Rosto do Diego | A batata já entra aqui |
| "No final, nós gastamos" | Rosto da Marina | A conta começa aqui: o euro sobe e para em € 36,50 na palavra |
| "Agora me diz aí..." (CTA) | Diego olhando para a câmera | A praça à noite, na chuva (IMG_3961); a placa do DS fica sobre os prédios |

- **Gancho:** abre com o Singular (IMG_3977), a pedido do Diego. "eu pedi o Singular" usa o Singular chegando à mesa (IMG_3975), para não repetir a imagem.
- **Cortes na palavra:** ver `_tmp/conferir_A.json`. A única passagem sem corte seco é Madrid → Salvador (chicote, troca de lugar).
- **Sem tratamento de cor:** só a conversão técnica HLG → SDR (Reinhard, npl 203), o recorte, a estabilização e a aproximação lenta nos planos de comida e nas fotos (CLAUDE.md, 12).
- **Estabilização:** tremor restante de 0 px na maioria dos planos. Exceções:
  - Na B, o Singular chegando (IMG_3975) ainda balança ≈ 21 px da fonte (≈ 11 px na tela).
  - A Marina sem zoom fica sem margem para estabilizar: sobram 7 px da fonte (≈ 4 px na tela).
- **Batata:** o acervo tem só 7,6 s dela (IMG_3972 e IMG_3973). Ela aparece 4 vezes, sempre em trechos ou enquadramentos diferentes.
- **Fotos da internet:** Salvador (Farol da Barra, Fotos Gov/Ba, CC BY 2.0) e a câmara de maturação (Filipe Fortes, CC BY-SA 2.0), as duas do Wikimedia Commons. Os créditos vão na legenda do post. A foto de Salvador tem 949 px de altura e fica um pouco mais macia que o vídeo. Não existe foto livre da fachada ou do salão da Hundred: o salão e a praça são do acervo.
- **Versão B:** os 9 planos de comida entram na horizontal "em pé". A legenda, os nomes e os números ficam na vertical, para quem não vira o celular continuar lendo.

## 3. Texto na tela

- **Legenda:** grupos de 1 a 4 palavras. Cada palavra fica âmbar quando é dita. O maior grupo tem 772 px, dentro do limite de 800 px. Sem degradê e sem caixa: só a sombra nas letras.
- **Nomes e números** (só o que está na fala) entram na palavra e ficam brancos: 19:40, SINGULAR, JOHNNY DRAMA, 60 DIAS / DRY AGED, EXPECTATIVA, PEDIDO OBRIGATÓRIO. Em âmbar eles sumiam sobre o pão e a batata. O âmbar fica no gancho e na legenda.
- **Notícia** (pedido do Diego): um cartão com o título real entre aspas, o veículo e a data (Madrid Secreto, 30/04/2026). O cartão não imita o site. O trecho "elegida la mejor del mundo por tercer año consecutivo" é marcado em âmbar quando o Diego diz "3 anos".
  - O ranking é o The World's Best Burgers: 1º lugar em 2024, 2025 e 2026.
  - **Atenção:** o 3º título saiu em 29–30/04/2026, depois da visita. A fala está certa hoje.
  - O ranking elege a hamburgueria, e a imprensa chama de "la mejor hamburguesa".
- **Conta** (pedido do Diego, euro e real): começa em "No final, nós gastamos" com o euro subindo e para em € 36,50 no instante em que o valor é dito; "≈ R$ 221,64" entra 0,45 s depois.
  - O real é o câmbio de referência do BCE de 20/03/2026 (€ 1 = R$ 6,0724), sem IOF. Não é o valor cobrado no cartão.
  - A nota do câmbio vai na legenda do post.
  - Os itens (batata, 2 hambúrgueres, 2 cocas) entram quando são ditos.
  - O "≈" é desenhado, porque a Anton não tem esse glifo.

## 4. Som

| Momento | Som | Volume |
|---|---|---|
| A notícia entra ("tem um hambúrguer") | `PDX_obturador` | −8 dB da voz |
| Chicote Madrid → Salvador | `PDX_swish` | −6 dB |
| O valor para em € 36,50 | `PDX_impacto` | −4 dB |
| Placa do CTA | `clack` (DS) | −6 dB |

**Sem o `keen`** no fim do gancho: pedido do Diego para este Reel (07/12/2026, "não precisa do keen"). A regra geral (CLAUDE.md, 12) não muda. Os volumes são os de trabalho (REFERENCIA_EDICAO_FORMATOS, 4.1). A calibração depende da escuta do Diego.

## 5. DS V2

Só no CTA: a placa "COMENTA AQUI / @PRIMEIRODIAEM" com o módulo de seta, a Chegada e o clack (CLAUDE.md, 6). Do gancho até antes do CTA, valem as fontes e cores do formato (Anton, Inter 800, âmbar #E0AE5C), que não são do DS.

## 6. Pendências para o Diego

1. Ouvir a voz limpa (eco, timbre) e os pontos da tabela da seção 1.
2. Escolher A ou B.
3. Conferir a legenda do post (`../legenda_post.md`).
