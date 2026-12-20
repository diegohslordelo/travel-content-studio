# QA · Reel "Roma não quer você lá" (3 pulos do gato) · REV1

**Entrega:**
- `reel_roma-nao-quer-voce_rev1.mp4`: master, H.264 CRF 10, 284 MB.
- `reel_roma-nao-quer-voce_rev1_postar.mp4`: o mesmo vídeo em CRF 18, 86 MB, para baixar e subir.
- Capa: `capa_roma-nao-quer-voce_rev1.jpg`.
- Legendas do post: `legenda_post.md`.
- Créditos: `creditos.md`.
- Folha de quadros: `qa_frames/folha_1s.jpg`.

**Vídeos fora do git (20/12/2026):** o push dos dois `.mp4` foi recusado porque o repositório estourou a cota de Git LFS ("exceeded its LFS budget"). Eles foram entregues direto na conversa e podem ser refeitos com `bash scripts/render.sh` (os brutos estão em `fonte/`). Quando a cota for ampliada na conta do GitHub, basta adicioná-los neste caminho.

**Pedido do Diego (20/12/2026):**
- Pegar o vídeo dele na pasta do Drive `Roma/Reel/Naoquervcla` (`roma_quarto.mp4`, 256 s, todas as tomadas juntas).
- **Nenhuma edição de filtro ou de imagem**, porque o vídeo já vem editado.
- Transcrever e decupar **entre as tomadas, não dentro delas**, cortando cada tomada exatamente onde ele começa e termina de falar.
- Nas tomadas com erro, usar a **última** frase.
- Colocar a notícia que comprova a primeira frase (os milhões de turistas).
- Usar animações e imagens da internet ou do acervo, na mesma linha do Reel de Florença (branch `claude/hopeful-cray-bw452s`), que segue a estrutura da Disney.

**Veredito do Claude:** pronto para a sua escuta. Antes de postar, confira os pontos das seções 7 e 8, principalmente os prazos de 30 e 60 dias.

---

## 1. A fala: o que entrou

Entram **13 trechos**, um por tomada e na ordem da gravação. Cada um começa 0,07 s antes da primeira palavra e termina 0,10 s depois da última, sem acelerar. Nenhuma tomada foi cortada por dentro: o que sai é a tomada errada inteira ou o que vem antes ou depois da fala.

Nas tomadas repetidas ficou a **última completa**:

| Trecho | Entrou (s na gravação) | Ficou de fora |
|---|---|---|
| "Mas calma que eu vou te ajudar…" | 54,97–59,39 | a tentativa de 50,2 s |
| "E se você quer visitar uma área extra…" | 107,90–117,10 (3ª tomada) | as duas anteriores e um começo falso em 106,1–107,2 s (o alinhamento não reconhece palavra ali) |
| "Segundo, a Basílica de São Pedro…" | 147,81–154,89 | a tomada anterior, que termina em "Porra." |
| "E um extra do Vaticano…" | 168,67–177,52 | o "Ah," de 166,3 s, separado por 1,9 s de pausa |
| "E por último, eu te garanto…" | 200,58–207,24 (3ª tomada) | o começo falso "Eu te garanto" de 198,8 s e a tomada anterior |
| "O certo mesmo é ir pelas ruazinhas…" | 217,18–224,55 (2ª tomada) | "Vou fazer mais um" e a 1ª tomada |
| "Se você gostou, já me segue…" | 249,52–253,36 (2ª tomada) | "Obrigado" e a 1ª tomada |

**Corte no meio da sentada:** o "Pelo menos…" entra com você ainda se ajeitando na cadeira, como na Disney e em Florença.

**Leitura conferida:** a transcrição usou o Whisper large-v3 no arquivo inteiro. As trocas de tomada foram achadas por energia e por detecção de cena. O tempo de cada palavra vem do alinhamento forçado (MMS), e é nesse tempo que a palavra acende na legenda. Nenhum dos 11 cortes de cena da sua gravação (7,2 · 17,2 · 47,6 · 61,9 · 74,3 · 119,3 · 157,0 · 179,6 · 209,4 · 226,9 · 242,1 s) cai dentro de um trecho usado.

## 2. Decupagem visual (cena por cena)

Todo plano do acervo e todo trecho seu em tela cheia fica **2 s ou mais**, exceto o gancho, que tem 1,50 s (a duração da frase). Fotos ficam ≥ 1,27 s e animações ≥ 2,03 s. Cada troca cai numa palavra.

| # | Tempo (s) | Imagem | Fonte | Composição |
|---|---|---|---|---|
| 1 | 0,00–1,50 | O Coliseu ao fundo, com a fita zebrada. Gancho ROMA / NÃO QUER / VOCÊ LÁ. linha a linha | IMG_5252 | dividida · vídeo |
| 2 | 1,50–4,13 | Você entrando na cadeira. PELO MENOS… / NÃO SE VOCÊ FOR / igual a todo mundo | gravação | você em tela cheia |
| 3 | 4,13–7,80 | **A notícia:** print do Turismo Roma ("Turismo da record a Roma nel 2025") cai e assenta, com o marca-texto em "22,9 milioni" e em "2025 è stato l'anno record". Ao lado: QUASE 23 MILHÕES DE TURISTAS EM 2025 | turismoroma.it | dividida · animação |
| 4 | 7,80–10,40 | A multidão na Fontana di Trevi. SEM / ESTRATÉGIA | IMG_5067 | dividida · vídeo |
| 5 | 10,40–12,63 | "Aí você já imagina, né? A área que você quer ir no" | gravação | você em tela cheia |
| 6 | 12,63–13,90 | Coliseu por fora com o carimbo ESGOTADA | IMG_5255 (quadro) | dividida · foto |
| 7 | 13,90–16,13 | Teto da Capela Sistina. FICA DE FORA / CAPELA SISTINA | Commons, CC0 | dividida · foto |
| 8 | 16,13–17,87 | Piazza Navona cheia com o carimbo CARO. PAGA CARO / PRA COMER | IMG_5133 (quadro) | dividida · foto |
| 9 | 17,87–20,27 | "Mas calma que eu vou te ajudar e vou te dar três pulos" | gravação | você em tela cheia |
| 10 | 20,27–22,30 | O gato dá 3 pulos pela silhueta de Roma (Coliseu, Panteão, cúpula de São Pedro). 3 PULOS DO GATO | desenho | dividida · animação |
| 11 | 22,30–25,00 | Selo 1. Coliseu por fora. COLISEU / SITE OFICIAL | IMG_5255 | dividida · vídeo |
| 12 | 25,00–27,07 | "que eu vou deixar aqui na legenda, que é mais barato". LINK NA LEGENDA / mais barato | gravação | você em tela cheia |
| 13 | 27,07–29,43 | O Fórum visto do Palatino. + MONTE PALATINO / + FÓRUM ROMANO | IMG_5316 | dividida · vídeo |
| 14 | 29,43–32,30 | O subterrâneo do Coliseu. ÁREA EXTRA / SUBTERRÂNEO | IMG_5261 | dividida · vídeo |
| 15 | 32,30–34,90 | A arena e as arquibancadas. OU ÁTICO / VISTA PANORÂMICA | IMG_5260 | dividida · vídeo |
| 16 | 34,90–38,63 | Calendário com os 30 dias se acendendo da data da visita para trás e o carimbo ESGOTA. COMPRA / 30 DIAS / ANTES DA VISITA | desenho | dividida · animação |
| 17 | 38,63–41,07 | Selo 2. Praça de São Pedro com o obelisco. BASÍLICA DE / SÃO PEDRO | IMG_5387 | dividida · vídeo |
| 18 | 41,07–43,20 | Bonecos formam uma fila até a porta da igreja. FILAS / MUITO LONGAS | desenho | dividida · animação |
| 19 | 43,20–45,70 | Relógio sem hora escrita, com os ponteiros voltando 10 minutos. 10 MIN / ANTES DE ABRIR | desenho | dividida · animação |
| 20 | 45,70–47,97 | Colunata e fonte da Praça de São Pedro. EXTRA DO / VATICANO | IMG_5392 | dividida · vídeo |
| 21 | 47,97–49,37 | Teto da Capela Sistina (outro enquadramento). CAPELA / SISTINA | Commons, CC0 | dividida · foto |
| 22 | 49,37–52,57 | Calendário de 2 meses com os 60 dias acendendo. ABRE / 60 DIAS / ANTES DA VISITA | desenho | dividida · animação |
| 23 | 52,57–54,57 | "A gente não conseguiu comprar e perdemos" | gravação | você em tela cheia |
| 24 | 54,57–58,20 | Selo 3. A carbonara de vocês. PRA COMER / EM ROMA | foto IMG_5544 | dividida · foto |
| 25 | 58,20–61,23 | Panteão. FOGE DA FRENTE / DOS PONTOS TURÍSTICOS, com o carimbo MAIS CARO | IMG_5115 | dividida · vídeo |
| 26 | 61,23–64,60 | Rua de Roma a pé. RUAZINHAS / DE DENTRO | IMG_5061 | tela cheia · vídeo · whip |
| 27 | 64,60–68,60 | Cardápio desenhado com 6 "fotos" de prato e o carimbo PEGA-TURISTA. CARDÁPIO / COM FOTO / DO PRATO | desenho | dividida · animação |
| 28 | 68,60–72,43 | Você: NÃO É PRA VER / correndo · É PRA QUEM CHEGA / preparado | gravação | você em tela cheia |
| 29 | 72,43–77,27 | Mirante no fim da tarde e a placa do DS V2: JÁ ME SEGUE AÍ / PRIMEIRO DIA → | IMG_5519 | tela cheia · vídeo |

**Equilíbrio (29 cenas, média de 2,7 s):**

| Tipo | Cenas |
|---|---|
| Você em tela cheia | 6 |
| Tela dividida com vídeo do acervo | 10 |
| Tela cheia com vídeo do acervo | 2 |
| Animações | 7 |
| Fotos | 5 (duas do teto da Sistina; dois quadros parados do acervo: Coliseu e Navona; a foto da carbonara) |

**Transições:** corte seco em tudo, como em Florença. A exceção é um **chicote** do Panteão para a rua, em "ruazinhas de dentro".

**Imagem que não engana (CLAUDE.md, 9):**
- Fita, gato, calendários, fila, relógio e cardápio são desenho chapado.
- O cardápio não é foto de restaurante real.
- O relógio não mostra hora, porque a fala não diz hora.
- A Capela Sistina é foto da internet, porque vocês não conseguiram entrar, e isso está dito na fala.

**Estabilidade:** o tremor de cada plano foi medido (`../_tmp/estabilidade.json`), e só entraram as janelas mais estáveis. Os planos andando (Coliseu por fora e a rua) foram estabilizados com `vidstab`, com zoom fixo de 5%.

## 3. Voz

| Medida | Valor |
|---|---|
| Fonte | Uma gravação (iPhone), já editada por você |
| Ruído de fundo | 39,4 dB abaixo da fala (mais ruído que em Florença, que tinha 54,8 dB). Redução de ruído em 77%, uma vez no arquivo inteiro |
| Tratamento | Passa-alta de 70 Hz · cada frase no mesmo loudness (41 frases, ganho limitado a ±6 dB) · compressor 2:1 · master |
| Frases antes → depois | −35,8 a −12,2 LUFS (desvio de 3,9 LU) → −24,0 a −14,6 LUFS (desvio de 1,4 LU) |

## 4. Identidade visual

- **Do gancho até antes do CTA:** a linguagem do formato tela dividida, a mesma de Florença e da Disney:
  - fonte Anton, Inter 800 e serifa itálica na palavra-chave;
  - âmbar `#E0AE5C`;
  - fita zebrada e carimbos em vermelho `#D63A2F`.

  Nenhum componente, cor ou som `PD_*` do DS.
- **Padrão de 19/11:**
  - legenda que acende palavra a palavra;
  - sem sombreado na base e sem caixa atrás do texto (fica só a sombra das letras);
  - sem grão, sem grade e sem filtro.
- **Cor:** nenhuma edição. Sua gravação e os vídeos do acervo são HDR (HLG) do iPhone, e a única mudança foi a conversão técnica HLG → SDR aprovada em 19/11 (Reinhard, npl 203; CLAUDE.md, 12). Ela não é filtro: sem ela, o vídeo sai lavado no render. As fotos entram como estão, só giradas pelo EXIF e reduzidas.
- **CTA:** placa do DS V2 (rótulo "JÁ ME SEGUE AÍ" + destino "PRIMEIRO DIA" + módulo de seta) na posição fixa, com Chegada e *clack* a −6 dB da voz.
- **Composição:** `design-system/remotion/src/roma/` (`Roma.tsx`, `Graficos.tsx`, `estilo.tsx`), id `Roma` no `Root.tsx`. Ela parte da de Florença, com o gato sobre a silhueta de Roma e três animações novas: calendário, fila e cardápio.

## 5. Medições

| # | Ponto | Resultado |
|---|---|---|
| 1 | Duração | 77,27 s (voz de 76,27 s + 1 s de cauda no CTA) |
| 2 | Formato | 1080 × 1920, 30 qps, H.264 CRF 10, AAC 320 kb/s 48 kHz |
| 3 | Áudio | **−14,0 LUFS** integrados, LRA de 1,1 LU, pico de **−1,5 dBFS** (limitador em −1 dBTP com sobreamostragem 4×) |
| 4 | Tempo na tela | Acervo e rosto ≥ 2,0 s (o gancho tem 1,50 s); fotos ≥ 1,27 s; animações ≥ 2,03 s |
| 5 | Legendas | 84 grupos, sempre em 1 linha, centrados em x 540, com no máximo 800 px |
| 6 | Nada na tela fora da fala | Todo texto na tela é palavra dita; os selos 1, 2 e 3 correspondem a "Primeiro", "Segundo" e "por último" |
| 7 | Sons | Sem *keen* e sem música, como em Florença. Efeitos `PDX_*` nos volumes de trabalho (swish −6, impacto −4/−6 dB da voz) e o *clack* do CTA |

## 6. Arquivos

| Arquivo | O quê |
|---|---|
| `edicao.json` | Trechos (in/out) da gravação e o texto conferido de cada fala |
| `transcricao_alinhada.json` | Tempo de cada palavra (alinhamento forçado) |
| `cenas.json` | Cenas ancoradas em palavras, planos, gancho, palavras-chave, legendas, sons e CTA |
| `voz_medicao.json` | Medição da voz |
| `scripts/` | `alinhar.py`, `preparar.py` e `render.sh` (rodam de dentro de `rev1/`) |
| `imagens/` | Print do Turismo Roma e teto da Capela Sistina |
| `../scripts/` | `transcrever.py`, `segmentar.py` e `estabilidade.py` (análise da gravação e do acervo) |

Os brutos ficam em `../fonte/`, fora do git:
- `fonte/quarto/roma_quarto.mp4`: a gravação;
- `fonte/acervo/`: 25 vídeos e 3 fotos de Roma baixados do Drive.

## 7. Decisões do Diego antes de postar

1. **"Abre 30 dias antes" (área extra do Coliseu) e "60 dias" (Capela Sistina):** estão na sua fala e no vídeo, mas **não consegui confirmar nenhum dos dois** em página oficial em 20/12/2026.
   - As páginas do Coliseu deram erro 503.
   - Um resumo de busca das páginas da Full Experience fala em compra "a partir de 7 dias" antes, o que conflita com os 30.
   - O site de ingressos do Vaticano não abre para acesso automático.

   Confira em ticketing.colosseo.it e em tickets.museivaticani.va. Se algum número estiver errado, dá para trocar só o texto e o calendário da cena, mas a fala continua dizendo o número.
2. **"O Coliseu no site oficial é mais barato":** é a sua experiência. A legenda do post leva o site (ticketing.colosseo.it), porque o vídeo promete o link "aqui na legenda".
3. **Duração de 77,3 s**, perto da Disney (78,5 s). A promessa ("três pulos do gato") cai aos 19,7 s, antes dos 20 s.

## 8. Conferir no ouvido (o Claude não escuta)

- **"23" e "2025" (f3):** o alinhamento deu nota baixa a esses números (0,23 e 0,00), e o marca-texto e a palavra acesa podem estar alguns décimos fora. A legenda acende pela posição estimada.
- **"10 minutos antes" (f8):** nota baixa no alinhamento (0,05–0,18). Confira se o "10 MIN" entra junto com a fala.
- **Emendas entre as tomadas:** 12 emendas no silêncio, sem espaço entre as falas. A de "Abre 30 dias" (f7), que começa depois de um começo falso cortado, merece atenção.
- **Ruído do quarto:** foi preciso mais redução de ruído que em Florença (77%). Confira se a voz não ficou "metálica".
- **Volume dos efeitos e do *clack*:** nenhum foi ouvido por humano.
