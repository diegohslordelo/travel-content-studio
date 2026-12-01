# QA · REV1 · Reel "3 erros que você não vai cometer em Roma" (Narrado)

**Veredito: ajustar 2 imagens e 1 escuta antes de postar.** As cenas da Capela Sistina (33,1 s) e de Trastevere (55,3 s) estão com imagem provisória porque o Wikimedia Commons e os outros bancos de foto livre bloquearam o acesso deste ambiente (erro 429) em 30/11/2026. O resto está pronto.

| Item | Valor |
|---|---|
| **Para postar** | `reel_roma-erros-acertos_rev1_hdr.mp4` · 1080 × 1920 · 30 qps · 68,2 s · **HDR HLG 10 bits** (HEVC Main10, BT.2020, arib-std-b67, tag hvc1) · AAC 256 kbps |
| Para ver em tela comum | `reel_roma-erros-acertos_rev1_sdr.mp4` (H.264, BT.709) e a prévia leve `reel_roma-erros-acertos_rev1_previa.mp4` (540 × 960) |
| Capa | `capa_roma-erros-acertos_rev1.jpg` (gancho completo sobre o pôr do sol do Pincio) |
| Áudio | −14,0 LUFS integrados, pico −1,1 dBFS (DS V2, 4.6). Só voz e efeitos: a música entra no app |
| Decisões e código | `rev1.json`, `rev1.py`, `hdr.py`, `alinhar.py` · composição `Narrado` em `design-system/remotion/src/formato/` |
| Quadros de QA | `qa_frames/` (uma imagem por cena, tirada da versão SDR) |

## Pedidos do Diego atendidos (30/11/2026)

| Pedido | Como ficou |
|---|---|
| "Não remova nenhuma palavra que eu disse" | As 10 gravações entram inteiras, na ordem do roteiro: 276 palavras. Cortes só no silêncio antes e depois de cada gravação (fala medida com silencedetect, folga de 0,06 s antes e 0,12 s depois). A voz não foi acelerada |
| "Não gostei das cores, deixe as filmagens o mais fiel ao real possível" | **As filmagens não passam por nenhuma conversão de cor**: o sinal HLG 10 bits do iPhone vai direto para o Reel (mesmo caminho do Bruges REV2, 23/11). Só giro, recorte 9:16, estabilização e redução para 1080 × 1920. **Medido:** médias de Y, U e V do Reel e do trecho original diferem no máximo 1,4 nível em 1023 (ruído de codificação). Saíram a Luz de passagem e o Clarão (mudavam a cor do quadro) |
| "Os ganchos e as legendas não estão com a mesma fonte e cores dos outros Reels" | Copiados do código dos Reels da Disney (19/11) e de Roma (29/11), sem mudar valor. **Gancho:** Anton, x 72, topo y 300, tamanho fixo por linha, sombra das letras, uma linha em âmbar `#E0AE5C` por bloco. **Legenda:** Inter 800 66 px, centro x 540, y 1320, grupos de 1 a 4 palavras (≤ 800 px medidos na fonte); o grupo entra branco e cada palavra fica âmbar quando é dita, e assim fica; a palavra dita sobe 3 px. Tempos do alinhamento forçado palavra a palavra (wav2vec2 PT), como nos outros Reels |
| "Sempre que usar animações, use uma imagem no fundo com opacidade" | Todas as animações ficam sobre imagem de Roma com véu `#14120F` a 40% (padrão do Reel de Roma de 29/11): subterrâneo filmado, corredores do subterrâneo, arena, Museus Vaticanos e Praça São Pedro. O cartão do Museu do Vaticano também tem a própria foto ao fundo |
| "Melhore a imagem de Trastevere" e "imagens da internet da Capela" | **Pendente**: ver "O que falta" |

## Como as filmagens ficaram fiéis (e mesmo assim estáveis)

O estabilizador do ffmpeg (vidstab) converte para 8 bits, o que estragaria o HDR. Por isso `hdr.py` mede o balanço da mão numa cópia reduzida (correlação de fase, trajetória menos a média móvel de 0,5 s) e move uma janela de recorte de 90% do quadro, com precisão de subpixel, sobre os quadros originais em 10 bits (OpenCV, uint16). Os gráficos, as fotos e os textos (SDR) entram no HLG pelo mapeamento de referência do ITU-R BT.2408 (branco SDR = 203 nits = 75% do sinal), como no Bruges REV2.

**Tremor (px na escala 1080), antes → depois:** todas as cenas terminaram em ≤ 1,85 px. As piores: IMG_5508 (subida do Gianicolo, 3,66 → 1,85), IMG_5151 (2,98 → 1,30), IMG_5278 (2,70 → 1,26). Detalhes em `_tmp/medidas_hdr.json` (fora do git).

## Linha do tempo

| Tempo (s) | Fala (resumo) | Imagem |
|---|---|---|
| 0,00–3,23 | Três erros que você não vai cometer em Roma, porque eu já cometi por você | Diego caminhando até o Coliseu (IMG_5252) + gancho "3 ERROS / QUE VOCÊ NÃO VAI / COMETER EM ROMA" e "PORQUE EU JÁ / COMETI / POR VOCÊ" |
| 3,23–4,89 | e três acertos para você copiar | Sol do Pincio (IMG_5205) + "E 3 ACERTOS / PARA VOCÊ / COPIAR" · `keen` com o pico no corte |
| 4,89–7,32 | O primeiro foi no Coliseu. Eu não reservei o subterrâneo e | Dentro do Coliseu, olhando o subterrâneo (IMG_5261), com zoom para dentro no fim |
| 7,32–11,00 | lá embaixo mostra … por trás da arena. | **Mergulho** para os corredores do subterrâneo e o subterrâneo visto de cima (fotos CC0) |
| 11,00–15,60 | Tem dois andares de túneis, de jaulas e 28 elevadores que subem as feras direto para a batalha. | Animação: corte do subterrâneo (2 andares, túneis, jaulas, 28 elevadores subindo, alçapões abrindo) sobre o subterrâneo filmado |
| 15,60–18,61 | Ele abre com 30 dias de antecedência e tem que se programar porque esgota. | Calendário "30 DIAS" + carimbo "ESGOTADO", sobre os corredores do subterrâneo |
| 18,61–24,23 | Em compensação, a gente foi na Arena, que abre com 7 dias … tamanho real do Coliseu. | A arena (IMG_5260) · calendário "7 DIAS" sobre a arena · panorama do Coliseu por dentro (IMG_5278) |
| 24,23–31,51 | Outro acerto foi reservar um final de tarde para o Terraço Pincio … é muito bonito. | Jardim do Pincio (IMG_5213) · Piazza del Popolo lá embaixo (IMG_5205) · o sol caindo ao lado da cúpula de São Pedro (IMG_5206) |
| 31,51–41,57 | Nós erramos no Museu do Vaticano e na Capela Sistina … a gente estava muito caro. | Museus Vaticanos (cartão, CC0) · **Capela Sistina: provisório** · tela genérica do ingresso no site oficial, "60 DIAS", "ESGOTADO" · "MUITO CARO" sobre a Praça São Pedro |
| 41,57–48,57 | Um acerto certamente foi chegar cedo no Vaticano … sem ninguém e sem fila. | Praça São Pedro vazia às 8h22 (IMG_5387), a fonte (IMG_5392), a Basílica (IMG_5407) |
| 48,57–56,20 | E o último erro foi ficar perto do Coliseu … Piazza Navona ou em Trastevere. | Rua da hospedagem (IMG_5251), o Coliseu (IMG_5255), Piazza Navona (IMG_5133) · **Trastevere: provisório** |
| 56,20–63,82 | E o nosso último acerto foi lá mesmo em Trastevere, na Praça Garibaldi … de lá de cima. | Praça Garibaldi (IMG_5519), subida no fim de tarde (IMG_5508), o vinho (IMG_5537), Roma à noite lá de cima (IMG_5540) |
| 63,82–68,24 | Já salva esse vídeo e manda pra quem vai conhecer Roma com você. | Volta ao caminho do Coliseu (loop) + **CTA do DS V2**: placa "MANDA PRA QUEM VAI / CONHECER ROMA →" com *clack* e legenda do DS |

## O que falta (franqueza)

1. **Capela Sistina (33,1–34,3 s):** está a ilustração das mãos da Criação de Adão sobre a foto dos Museus Vaticanos. A foto escolhida é o teto da Sistina de Gary Todd (**CC0**, `File:Vatican Ceiling of Sistine Chapel by Michelangelo (9809559286).jpg`). O Wikimedia respondeu 429 a todos os pedidos desde as 22h15 de 30/11; uma foto do rawpixel foi descartada por ter marca d'água discreta.
2. **Trastevere (55,3–57,4 s):** está a Ponte Sisto do acervo (a ponte que leva ao bairro). A troca prevista é a mesma foto aprovada no Reel de Roma de 29/11: **Piazza di Santa Maria in Trastevere** (Daderot, **CC0**). Também depende do Wikimedia.
3. Quando o acesso voltar: baixar as duas fotos para `../fonte/web/`, trocar as cenas `s15` e `s24` em `rev1.json` e rodar `python3 rev1.py fotos props render master qa` (a base HDR não muda).

## Conferir no ouvido (o Claude não escuta áudio)

- 12,2 s: "de **jaulas**" (o Whisper ouviu "de aulas"; a legenda diz "jaulas").
- 40,4 s: "a gente **estava** muito caro" (pode ser "achou" ou "tava").
- 4,4 s e 25,9 s: "**para** você copiar" e "**para** o Terraço Pincio" (pode ser "pra").
- Volume dos efeitos: `keen` (−6 dB da voz), impactos (−4/−6/−8 dB), página (−8 dB), *clack* (−6 dB). Sem música.

## Fatos

| Fato na fala | Situação |
|---|---|
| Subterrâneo: abre 30 dias antes | Página oficial (colosseo.it, Full Experience Underground) citada no QA do Reel de Roma (29/11) |
| Arena: abre 7 dias antes | Página oficial (colosseo.it, Full Experience Arena), mesma fonte |
| 2 andares de túneis, jaulas, 28 elevadores | Parco archeologico del Colosseo (colosseo.it): 28 elevadores no período flaviano |
| Museus Vaticanos: site oficial abre 60 dias antes | Guias de terceiros (thebettervacation.com, thevaticantickets.com); não achei a regra no site oficial (`tickets.museivaticani.va`). Conferir antes de postar |
| Hospedagem e acertos | Relato do Diego. Lugares e horários conferidos pelo GPS dos vídeos |

## Medições

| Ponto | Resultado |
|---|---|
| Duração | 68,2 s. **Acima dos 45–60 s pedidos**: a fala inteira tem ≈ 66,6 s, e o Diego pediu para não tirar palavra nem acelerar |
| Legenda | 84 grupos, 1 linha cada, ≤ 800 px medidos na fonte; nenhum texto na tela que não esteja na fala (exceto rótulos "SUBTERRÂNEO", "ARENA", "SITE OFICIAL", "INGRESSO", ditos na mesma fala) |
| Cor das filmagens | HLG original, diferença ≤ 1,4/1023 nas médias de Y, U e V |
| Sem sombreado na base, sem caixa atrás da legenda | Sim; só a sombra das letras |
| Transições | Corte seco na palavra em todas as trocas, menos 1 Mergulho ("lá embaixo") |
| DS V2 | Só no CTA (placa, legenda do DS, *clack*) |

## Exceções deste Reel (não viram regra)

- Duração de 68 s (fala inteira, pedido do Diego).
- Saída em HDR. Se o Instagram mostrar o Reel lavado no app, poste a versão `_sdr` e avise: a próxima revisão testa outro caminho.
