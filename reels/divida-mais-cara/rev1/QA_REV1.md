# QA · Reel "A dívida mais cara do mundo" · REV1 (21/12/2026)

**Veredito: ajustar antes de postar.** Faltam duas conferências humanas: (1) a sincronia com o "Usar áudio" no app; (2) o volume do `keen` junto com o áudio do Instagram.

## Pedido do Diego (21/12/2026)

Reel inspirador de viagem com o áudio original de @rlckjoe ("A Dívida Mais Cara do Mundo", 0:58,
https://www.instagram.com/reels/audio/40517092417904911/). Só imagens do acervo dele e da Marina: andando, abraçados, pontos turísticos bonitos e pôr do sol. O modelo é o do Reel de referência: gancho no alto, depois a legenda acompanhando a voz. A fonte é a dos Reels "0 euros". Selfies entram só nos trechos sem fala, em que os dois só sorriem para a câmera.

## Entrega

| Arquivo | Para quê |
|---|---|
| `reel_divida_rev1.mp4` | **Para postar.** 58,50 s, 1080 × 1920, 30 qps, HEVC 10 bits HLG (cor dos brutos, sem tratamento). O som é só o `keen` no fim do gancho. Fora do git (`*.mp4`). |
| `reel_divida_rev1_previa.mp4` | Só para conferir. 720p SDR, com o áudio gravado da tela + `keen`. **Não postar** (áudio de terceiro e com um corte de 0,1 s em 0,25 s, defeito da gravação da tela). |
| `tempos.json` | Cortes: fonte, entrada, de/até e tremor medido |
| `textos.json` | Cada estado do texto, com tempo e caixa (todas dentro de x 72–944 · y 256–1440) |
| `transcricao_audio.json` | Transcrição do áudio (faster-whisper large-v3, palavra a palavra; tempo da gravação, áudio começa em 1,40 s) |
| `qa_frames/quadros_previa.jpg` | 16 quadros da prévia |

**Como postar:** abra o áudio no Instagram, toque em "Usar áudio" e escolha este vídeo. O áudio começa do início, e o vídeo foi cortado para "Cara, demorei..." cair em 0,0 s. Ele termina em 58,50 s, no fim de "depois."; o Reel volta ao gancho sem pausa. Deixe o som original do vídeo ligado (é o `keen`) e ajuste o volume no app. O volume de trabalho é −6 dB (CLAUDE.md, 12), e ninguém ouviu a mistura.

## Texto (modelo da referência, fonte da série "0 euros")

- **Gancho** (0–9,68 s, sem legenda, como na referência): "A DÍVIDA / MAIS CARA / DO MUNDO", Montserrat ExtraBold 84 px, caixa alta, branco com contorno preto de 7 px, topo em y 290. Em 2 linhas, "A DÍVIDA MAIS CARA" teria 963 px e passaria da zona segura; por isso ficou em 3 linhas.
- **Legenda** (9,68 s até o fim): Montserrat ExtraBold 62 px, contorno de 5 px, centrada em x 540 e no y 1250 (`layout.reel.zone-caption-y`). As palavras entram uma a uma, no tempo da fala, como na referência. A palavra dita fica em amarelo `#FFC21A` (padrão de 19/11/2026). Os grupos têm até 2 linhas de 808 px.
- O texto da legenda é o que se fala. Onde a transcrição ouviu "estou" e "estiver", a legenda segue o autor do áudio: "tô" e "tiver". A fala "Mas pô, Rick" é do áudio original e foi mantida.

## Cortes (21, secos, cada um numa palavra)

| De–até (s) | Imagem | Fonte | Palavra do corte |
|---|---|---|---|
| 0,00–5,40 | Amsterdam, canal com céu rosa (14/03, 18h53) | IMG_2068 | gancho |
| 5,40–9,68 | Barcelona, Marina andando até o Palau Nacional | IMG_0568 | "E é bem provável" |
| 9,68–14,18 | Bruxelas, praça acendendo as luzes (15/03, 19h02) | IMG_2397 | "Não tô falando" |
| 14,18–17,34 | Florença, mirante no fim de tarde | IMG_5519 | "Eu tô falando" |
| 17,34–19,80 | Asa do avião chegando em Amsterdam | IMG_1369 | "Ah, quando sobrar… viajo" |
| 19,80–21,92 | Selfie dos dois sorrindo, sem fala (Barcelona) | IMG_0697-1 | "…eu descanso" |
| 21,92–24,62 | Selfie dos dois no Mont des Arts, sem fala (Bruxelas) | IMG_2290 | "…eu aproveito" |
| 24,62–28,55 | Casa Milà acendendo (10/03, 19h05) | IMG_1105 | "Meu parceiro" |
| 28,55–31,14 | Casa Batlló de baixo para cima | IMG_1093 | "Mas pô… construir" |
| 31,14–33,60 | Selfie dos dois no Vondelpark, sem fala | IMG_1691 | "Claro que tem" |
| 33,60–35,90 | Castelo da Disney ao entardecer | IMG_3536 | "Só que tem uma armadilha" |
| 35,90–38,50 | Marina andando no Bairro Gótico | IMG_0955 | "Você acredita" |
| 38,50–40,78 | Marina andando na viela de Bruges | IMG_2427 | "sem contas" |
| 40,78–43,94 | Rio Arno no pôr do sol (Florença) | IMG_5634 | "E sabe quando" |
| 43,94–44,84 | Sol se pondo no Pincio (Roma) | IMG_5206 | "Nunca!" |
| 44,84–47,60 | Marina andando em Amsterdam no fim de tarde | IMG_2074 | "Sempre vai ter" |
| 47,60–50,10 | Ponte de Florença no pôr do sol | IMG_5809 | "Então, meu parceiro" |
| 50,10–51,84 | Os dois juntos no trem, sem fala (Barcelona) | IMG_0492 | "ganhe dinheiro" |
| 51,84–54,04 | Marina andando na alameda de Bruges | IMG_2594 | "mas aproveita o caminho" |
| 54,04–56,40 | Horizonte de Florença no pôr do sol | IMG_5963 | "Porque o tempo" |
| 56,40–58,50 | Grande Canal de Veneza no pôr do sol | IMG_6098 | "que você não consegue pagar depois" |

Como as imagens foram escolhidas: um modelo de imagem (CLIP) ordenou as miniaturas de todo o acervo do Drive (`Youtube/analise/<cidade>/linhas`). Também filtrei pelo horário de gravação perto do pôr do sol de cada cidade e por vídeos sem fala, para as selfies. A escolha final foi feita olhando as miniaturas. Os planos com mais tremor (Bruxelas 7,7 px/quadro e Bruges 7,3) foram estabilizados por translação.

## Pendências e riscos

- **Direitos do áudio:** é áudio original de outro criador. Ele só entra pelo "Usar áudio" do Instagram, que dá o crédito. Não gravar o áudio no arquivo postado nem usar fora do Instagram (TikTok, YouTube).
- **Fora da marca?** O áudio fala de dinheiro e tempo, e não do "primeiro dia". O perfil ganha pelo pilar "coisas boas que valem a pena". A voz não é do Diego e o áudio cita "Rick". É uma decisão editorial do Diego.
- **Sem CTA nem ativo do DS:** segue o modelo da referência, que termina na última frase e volta ao início. Isso deixa o critério 6 do CLAUDE.md (marca no CTA) em aberto. Se o Diego quiser, cabe um "Segue @primeirodiaem" sobre Veneza nos últimos 2 s.
- **Sincronia:** a transcrição é automática e o áudio foi gravado da tela. Conferir no app se as palavras batem; se houver atraso fixo, o ajuste é no início do áudio no app.
- **Itália:** IMG_5519, 5634, 5206, 5809, 5963 e 6098 são da viagem de 2024/25. Os familiares podem aparecer (Diego, 15/10/2026), mas nesses planos só aparecem de longe ou nem aparecem.
