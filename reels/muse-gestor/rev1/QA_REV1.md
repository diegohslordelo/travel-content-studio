# QA · REV1 · Reel "Muse gestor de viagens"

Reel montado do plano de corte do Diego (`../PLANO_DE_CORTE.md`) com a fala real dele (`../fonte/diego.mp4`) e a gravação de tela do app (`../fonte/tela.mp4`). Duas versões:

| Versão | Arquivo | Diferença |
|---|---|---|
| Exata | `reel_muse-gestor_rev1_exata.mp4` | Corte 01 (gancho) com o produto em tela cheia, como no plano |
| Gancho dividido | `reel_muse-gestor_rev1_gancho-dividido.mp4` | Corte 01 em tela dividida (produto em cima, Diego embaixo) |

Prévias leves (540 × 960): `*_previa.mp4`. Folhas de conferência: `qa_frames/`.

## 1. Decisões do Diego aplicadas neste Reel

| Decisão | Como entrou |
|---|---|
| Decupar **só entre tomadas**, com o mínimo de espaço | 9 tomadas identificadas na junção de imagem; cada uma entra inteira, da 1ª à última palavra, com 0,07 s antes e 0,10 s depois (≈ 0,17 s entre tomadas). Nenhum corte dentro de tomada |
| **Não apagar nenhuma palavra** | 219 palavras na fala final; a transcrição do Reel pronto bate com a dos brutos (diferenças só de grafia, ver 4) |
| **Não mexer em filtro ou cor** | Nenhum ajuste de cor. Só a conversão técnica HDR (HLG, iPhone) → SDR, obrigatória para o vídeo não sair lavado no Instagram (a mesma da Disney, sem ajuste criativo). A gravação de tela só passa de faixa cheia para faixa de vídeo (BT.709) |
| Legenda acompanhando a fala e ficando colorida | Grupo branco; cada palavra fica âmbar no instante em que é dita (alinhamento forçado palavra a palavra) |
| Logo do Muse quando ele explica o que é | Ícone oficial recortado da página da Meta (ai.meta.com/muse), num cartão branco que salta em "Muse, o agente pessoal de IA da Meta" e sai em "Ele te entrevista" |
| **Mascote no gancho** (15/12/2026) | O Jolly, mascote do Muse, salta ao lado do "PRO MUSE" quando o Diego diz "Muse" (1,44 s): mola 0 → 115% → 95% → 100%, giro −12° → 0, depois balanço leve até o corte; som `PDX_swish` (−6 dB da voz). Recortado de um quadro parado da gravação de tela do próprio app (`public/img/muse_mascote.png`); a Meta não publica o mascote em alta resolução (página oficial e App Store só o têm pequeno) |
| **Fontes do DS V2, sem contorno** (15/12/2026) | Títulos em Barlow Condensed (gancho em TIPO.h1 128 px / 800 e "PRO MUSE" em TIPO.display 168 px; títulos e rótulos em TIPO.h2 80 px / 700); legenda em Barlow 700 56 px (TIPO.caption). Sem contorno nas letras: só a sombra de texto do DS (Legendas, 3.1). Saíram a Anton, a Inter e o contorno |
| **Sobreposição só com opacidade; app mostrado = só a legenda** (15/12/2026) | Título, rótulo, logo e mascote só entram sobre o véu do DS (grafite #121317 a 63%, `opacity.op-scrim`), cobrindo só a área do produto; nos momentos em que o app está sendo mostrado, não há nada por cima além da legenda. Saíram os círculos de destaque do plano; o destaque fica com a aproximação lenta |
| **Misturar tela dividida, produto em tela cheia e Diego em tela cheia** (15/12/2026) | Ver 2 |

**Exceções registradas (só neste Reel):** o CLAUDE.md (6) diz "DS só no CTA dos Reels" e (12) que o contorno escuro da legenda e do gancho fica. As fontes do DS no Reel inteiro, a retirada do contorno e o véu sob as sobreposições são decisões do Diego para este vídeo; não viram regra geral sem ele dizer. A cor do destaque da legenda continua o âmbar do formato (`docs/FORMATOS_REELS.md`, 6), porque o pedido foi só de fonte.

**Legenda sobre o app claro:** sem contorno e sem véu, a letra branca não se lê no bege do app. Nos planos de produto em tela cheia sem véu (04, 06a depois do rótulo, 09), a legenda usa a sombra do DS com um halo escuro mais denso (`SOMBRA_LEGENDA_CLARO`, ainda sombra, sem linha). O âmbar sobre o bege fica no limite: **confira no celular**. Se não agradar, as saídas são (a) esses três planos virarem tela dividida (a legenda cai sobre o Diego) ou (b) um véu só na faixa da legenda, o que o padrão de 19/11 hoje proíbe.

## 2. Composição por cena (por que cada uma)

| Cena | Tempo | Composição | Fala | Motivo |
|---|---|---|---|---|
| 01 | 0,00–3,70 | Produto cheio (exata) / dividida | "Eu entreguei minha viagem pro Muse…" | Resultado primeiro: o total de R$ 5.316,97 é a prova do gancho |
| 02a | 3,70–6,23 | **Diego cheio** | "Porque montar roteiro com IA é fácil. Difícil é você saber" | Virada de conflito, fala direta; descanso depois do produto |
| 02b | 6,23–8,20 | Dividida | "do quanto você cotou, o que você já pagou" | Mostra o painel com cotado × pago |
| 02c | 8,20–11,27 | Dividida | "achar os ingressos no e-mail… fatura do cartão" | Ingressos do e-mail |
| 03a | 11,27–15,23 | Dividida + logo | "Eu transformei o Muse, o agente pessoal de IA da Meta…" | Apresentação do Muse com o logo |
| 03b | 15,23–17,13 | Dividida | "Ele te entrevista, cria o seu perfil" | Diagnóstico |
| 04 | 17,13–20,17 | Produto cheio | "e depois faz tudo baseado no seu estilo, ritmo e bolso" | Perfil Econômico → Conforto → Luxuoso |
| 05 | 20,17–22,30 | **Diego cheio** | "E o melhor é que é gratuito, tá? Ele monta um" | Frase direta, de impacto; o corte para o painel cai na palavra "painel" |
| 06a | 22,30–25,03 | Produto cheio | "painel com tudo o que você precisa pro seu destino de viagem" | O painel inteiro |
| 06b | 25,03–29,10 | Dividida | "Vermelho… amarelo… verde…" | Os selos de status |
| 07 | 29,10–31,77 | Dividida | "É muito simples, cotação de um lado e gasto real do outro." | Cotação × Real |
| 08a | 31,77–33,83 | **Diego cheio** | "E o diferencial é que com sua permissão ele" | "O diferencial": virada |
| 08b | 33,83–35,43 | Dividida | "acessa seu e-mail e pega todas as" | Reservas do e-mail |
| 08c | 35,43–37,70 | Dividida | "reservas de passagem, hospedagem, passeio" | Voo, hotel e ingresso |
| 09 | 37,70–38,80 | Produto cheio | "e deixa em um lugar só." | Selo "2 PDFs" |
| 10a | 38,80–40,17 | Dividida | "Ainda monitora as alterações" | Monitoramentos |
| 10b | 40,17–42,83 | Dividida | "e te avisa se você esqueceu de algo que estava planejado." | Dia a dia |
| 11 | 42,83–47,43 | **Diego cheio** | "Ele não decide a viagem para você. Ele tira a parte chata…" | A mensagem que fica: o rosto, sem produto |
| 12 | 47,43–52,00 | CTA (painel desfocado + placa do DS) | "Comenta Muse que eu te mando prompt…" | CTA do plano |

Regras conferidas pelo script (`scripts/reel.py props` para se alguma falha): Diego em tela cheia ≥ 2 s (`docs/FORMATOS_REELS.md`, 4; menor: 2,07 s); nenhum plano de produto > 5 s (plano de corte; maior: 4,07 s).

**Momentos de sobreposição (véu + texto)**, escolhidos onde a fala não aponta para um detalhe do app:

| Texto | Tempo | Cena | Fala por baixo |
|---|---|---|---|
| ENTREGUEI / MINHA VIAGEM / PRO MUSE + mascote | 0,00–3,70 | 01 | "Eu entreguei minha viagem pro Muse…" |
| Logo do Muse | 11,83–15,24 | 03a | "o agente pessoal de IA da Meta, no meu gestor de viagens" |
| ELE CRIA SEU PERFIL / DE VIAGENS | 15,23–17,13 | 03b | "Ele te entrevista, cria o seu perfil" |
| 01 · COTADO NÃO É PAGO | 22,30–23,90 | 06a | "painel com tudo o que você…" |
| 02 · NADA FICA SOLTO | 29,10–30,70 | 07 | "É muito simples, cotação de um lado" |
| 03 · TUDO NUM LUGAR SÓ | 33,83–35,43 | 08b | "acessa seu e-mail e pega todas as" |
| ELE MONITORA / E ORGANIZA | 38,80–40,17 | 10a | "Ainda monitora as alterações" |

Fora dessas janelas o app aparece limpo, só com a legenda. **Nada sobre o Diego em tela cheia:** o título fica em y 284 e o rosto ocupa y ≈ 510–1020. Por isso o "COMENTA MUSE" do corte 11 fica só no CTA (placa), e o gancho não se repete no corte 02.

## 3. Diferenças em relação ao plano

| Ponto | Plano | Reel | Por quê |
|---|---|---|---|
| Falas | Roteiro do plano | Fala real gravada, completa | Pedido do Diego: transcrever e não apagar nenhuma palavra |
| Corte 04 | Prompt sendo colado, borrado | Escolha de perfil (Econômico → Conforto → Luxuoso) | A gravação de tela não tem a cena do prompt |
| Corte 05 | Etapa Cidades | Diego em tela cheia ("é gratuito, tá?") | Mistura de composições pedida pelo Diego |
| Corte 11 | Etapa Dia a dia + "COMENTA MUSE" | Diego em tela cheia, sem texto no topo | Idem; o texto cobriria o rosto |
| Rótulos 01/02/03 | Labels na edição | Barlow Condensed 700 80 px, número em âmbar, sobre o véu por 1,4–1,6 s | Fontes do DS; sobreposição só com opacidade |
| Círculos (cortes 06 e 10) | Círculo no total e no selo | Sem círculo; a aproximação lenta faz o destaque | Pedido do Diego: sobre o app mostrado, só a legenda |
| Gancho no corte 02 | Texto do gancho continua | Só no corte 01 | O 02 abre com o Diego em tela cheia e depois mostra o app |

Proibidos do plano conferidos nas folhas de quadros: sem África do Sul, sem e-mail aberto, sem código e sem PDF aberto. O botão "Abrir PDF" aparece, mas ninguém toca nele.

## 4. Conferir no ouvido (o Claude não escuta)

A transcrição é automática (Whisper large-v3 conferido com wav2vec2). Confira estes trechos:

- "montar roteiro com **IA**" (o Whisper ouviu "Ié")
- "**do quanto** você cotou"
- "pro **Muse**" e "**pro seu destino**"
- "**para** você" (T8) e "**para** você também" (T9): a legenda segue o que os modelos ouviram
- "Comenta **Muse** que eu te mando **prompt**" (um modelo ouviu "Comenta a Muse")
- "sem gastar **à toa**"

## 5. Técnico

- 1080 × 1920, 30 fps, H.264 (crf 16) + AAC 320 kbps 48 kHz, 52,00 s (51,00 s de voz + 1 s de CTA no fim).
- Voz: passa-alta 70 Hz + redução leve de ruído; master −14 LUFS, pico verdadeiro ≤ −1 dBTP (DS V2, 4.6).
- Efeitos (−6 dB da voz, `docs/REFERENCIA_EDICAO_FORMATOS.md`, 4.1): `keen` com o pico no corte 01 → 02a (padrão de edição); `PDX_swish` na entrada do mascote e na do logo; `PD_clack_v1` na placa do CTA.
- Sem música (o Diego coloca no app).
- Sem sombreado na base, sem caixa atrás da legenda; só o contorno escuro das letras.

## 6. Como refazer

De dentro de `reels/muse-gestor/` (brutos em `fonte/`, fora do git):

```
python3 scripts/decupar.py        # tomadas → public/diego.mp4 e _tmp/voz_bruta.wav
python3 scripts/alinhar.py        # palavra a palavra → _tmp/palavras.json
python3 scripts/logo_muse.py      # logo → public/img/muse_logo.png
python3 scripts/reel.py props && python3 scripts/reel.py telas && python3 scripts/reel.py sons
python3 scripts/reel.py render && python3 scripts/reel.py quadros
```

## 7. Fontes externas

- Logo e descrição do Muse ("agente pessoal de IA da Meta"): https://ai.meta.com/muse/ e https://en.wikipedia.org/wiki/Muse_(AI_agent).
- Mascote "Jolly" (nome e autoria): https://axios.com/2026/09/25/ai-doom-meta-muse-mascot. A imagem usada vem da gravação de tela do app feita pelo Diego.
