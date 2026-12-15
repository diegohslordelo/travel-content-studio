# QA · Reel "Ah, mas Florença é muito cara..." · REV1 (15/12/2026)

**Veredito: ajustar antes de postar.** O vídeo está renderizado e passou na conferência técnica. Faltam três coisas do Diego:

1. **Confirmar que quem anda no gancho é ele** (IMG_5980, ver "Gancho").
2. **Comida:** não entrou nenhuma, porque não há preço de comida de Florença registrado (ver "Comida").
3. **Pôr a música no Edits** (o vídeo sai mudo, CLAUDE.md, 12).

**Pedido do Diego (15/12/2026):** Reel de Florença no formato do "Ir pra Amsterdam é muito caro" (`reels/amsterdam-gratis/`, REV5 e REV6, branch `claude/kind-ritchie-xkru1r`). Gancho de 0 a 3 s com ele andando, cerca de 10 a 12 lugares grátis de 2,5 s, até 2 comidas baratas com preço real, final de 6 s com a CTA nos últimos 3 s. Sem música, sem `keen` e sem voz. Texto gravado no padrão de 14/12/2026 (Montserrat).

## Linha do tempo

30 qps, 34,00 s, 1020 quadros. Hora local da gravação (`acervo/italia/indice.tsv`).

| De–até (s) | Corte | Texto na tela | Fonte | Entrada (s) | Gravado em | GPS |
|---|---|---|---|---|---|---|
| 0,0–3,0 | Gancho | AH, MAS / FLORENÇA / É MUITO CARA... + "Olha quanto custa ver isso:" | IMG_5980 | 0,60 | 30/12, 17h44 | Ponte alle Grazie, à noite |
| 3,0–5,5 | Duomo | Duomo de Florença · 0 euros | IMG_5560 | 2,30 | 28/12, 12h38 | Piazza del Duomo |
| 5,5–8,0 | Ponte Vecchio | Ponte Vecchio · 0 euros | IMG_5648 | 1,00 | 28/12, 16h54 | Ponte alle Grazie, olhando a Ponte Vecchio |
| 8,0–10,5 | Signoria | Piazza della Signoria · 0 euros | IMG_5582 | 0,20 | 28/12, 13h16 | Piazza della Signoria |
| 10,5–13,0 | Duomo por dentro | Duomo por dentro · 0 euros | IMG_5832 | 4,00 | 30/12, 10h42 | Duomo |
| 13,0–15,5 | Loggia | Loggia dei Lanzi · 0 euros | IMG_5587 | 9,00 | 28/12, 13h28 | Piazza della Signoria |
| 15,5–18,0 | Arno | Pôr do sol no Arno · 0 euros | IMG_5811 | 1,00 | 29/12, 17h08 | Lungarno, perto da Ponte Santa Trinita, olhando para oeste |
| 18,0–20,5 | Campanário | Campanário de Giotto / (por fora) · 0 euros | IMG_5560 | 6,00 | 28/12, 12h38 | Piazza del Duomo |
| 20,5–23,0 | Rampas | Rampas do Poggi · 0 euros | IMG_5892 | 8,30 | 30/12, 15h14 | Rampe del Poggi |
| 23,0–25,5 | Palazzo | Palazzo Vecchio / (por fora) · 0 euros | IMG_5583 | 2,30 | 28/12, 13h23 | Piazza della Signoria |
| 25,5–28,0 | Piazzale | Piazzale Michelangelo · 0 euros | IMG_5905 | 8,00 | 30/12, 15h34 | Piazzale Michelangelo |
| 28,0–34,0 | Final | Sem texto de 28 a 31 s; CTA de 31 a 34 s | IMG_5939 | 23,00 | 30/12, 16h03 | Piazzale Michelangelo, panorama com o Duomo |

Os tempos, recortes e medidas de cada corte estão em `tempos.json`; os IDs do Drive, em `../fontes_drive.tsv`.

## Como os planos foram escolhidos

Foram baixados 32 candidatos (2,1 GB, em `../fonte/`, fora do git) a partir das folhas de contato `analise/Italia/folhas/folha_01` a `folha_10` e do acervo. Entraram 11 clipes; a IMG_5560 dá dois cortes (Duomo e Campanário, trechos diferentes).

- **Tremor:** medido por correlação de fase quadro a quadro, em px por quadro no bruto. Nos cortes com panorâmica (Duomo 10,0, Signoria 7,8, Loggia 6,9) o número inclui o movimento intencional da câmera; a parte tremida sai na estabilização.
- **Estabilização:** só por translação (média móvel de 21 quadros), com margem de 4%. Mudança em relação a Amsterdam: a trajetória é estendida nas pontas por reflexão, e não repetindo o último valor, para a correção não bater no limite em planos com panorâmica. Só o corte da Piazzale tem 8 quadros encostados no limite de 22 px (o resto do tremor, nesses quadros, fica visível; na folha não aparece).
- **Torto:** rolagem medida pelas linhas quase verticais (Hough). Todos os planos usados ficam entre −1,7° e +0,4°. A inclinação que se vê no Palazzo Vecchio é perspectiva (câmera apontada para cima), não rolagem: medida −0,36° no trecho usado.
- **Cabeça para baixo:** nenhum clipe usado precisou de giro de 180°.
- **Cor:** sem tratamento. O vídeo continua em HLG/BT.2020, como os brutos.
- **FPS:** os brutos são 30 qps, exceto IMG_5648 e IMG_5811 (29,97). A saída é 30 qps; nesses dois cortes a diferença é de 0,1% e não se percebe.

**Rejeitados por qualidade:**

| Clipe | Lugar | Motivo |
|---|---|---|
| IMG_5570 | Duomo | Torto (rolagem ≈ −9°) |
| IMG_5554 | Duomo | Torto (−2,6° a −4,6°) |
| IMG_5600 | Palazzo Vecchio ao entardecer | Torto (−4,4°) |
| IMG_5880, IMG_5881 | Torre San Niccolò | Tremidos. A torre também passou a cobrar 8 € em 01/02/2026 |
| IMG_5854–5859 | Venchi (crepe) | Ninguém aparece comendo |

**Subpasta "Florença" do Drive:** os arquivos IMG_72xx e IMG_73xx são de Salvador (28/10/2026, iPhone 17 Pro), não de Florença. Não foram usados.

## Fatos conferidos (web, 15/12/2026)

| Lugar | O que vale hoje | Fonte |
|---|---|---|
| Duomo (catedral) | Entrada grátis, sem reserva. Cúpula, campanário, batistério e museu são pagos (Brunelleschi Pass) | [Opera di Santa Maria del Fiore](https://tickets.duomo.firenze.it/en/product/tickets/brunelleschi-pass/3006/13344); [Megan Starr](https://www.meganstarr.com/visit-florence-cathedral/) |
| Campanário de Giotto | Subir é pago, por isso "(por fora)" | Mesma fonte |
| Loggia dei Lanzi | Desde 23/01/2026 exige um **ingresso gratuito** retirado no local. Continua 0 euros | [Gallerie degli Uffizi](https://www.uffizi.it/en/notices/loggia-dei-lanzi-free-ticket) |
| Palazzo Vecchio | Museu pago, por isso "(por fora)" | Musei Civici Fiorentini (não reconferido nesta revisão) |
| Torre San Niccolò | 8 € desde 01/02/2026 (não entrou) | La Nazione; Italia Oggi |
| Piazza della Signoria, Ponte Vecchio, Lungarno, Rampe del Poggi, Piazzale Michelangelo | Espaço público, sem cobrança | — |

O carrossel `carrosseis/florenca-3-dias/rev1/QA_REV1.md` (branch gallant-ramanujan) já registrava o Duomo a 0 euros pela mesma fonte oficial.

**Ressalvas de conteúdo:**
- **Pôr do sol no Arno:** o GPS fica perto da Ponte Santa Trinita, olhando para oeste; a ponte no quadro provavelmente é a Ponte alla Carraia. Por isso o texto é genérico, sem nomear a ponte.
- **Piazzale Michelangelo:** o Davi que aparece é a réplica de bronze da praça, não o original (que fica na Galleria dell'Accademia, paga).
- **Rampas do Poggi:** há uma pessoa de roupa vermelha deitada, se alongando, no chão do plano. É cena real; se incomodar, dá para trocar a entrada.
- **Campanário:** o sol estoura no fim do corte (último ~0,5 s).
- **Concentração:** três cortes são do Duomo (fachada, dentro, campanário) e três da Signoria (praça, Loggia, Palazzo). São lugares diferentes e grátis, mas o vídeo fica concentrado em dois pontos.

## Gancho

- IMG_5980: homem jovem de mochila preta e jaqueta cáqui, andando de costas para a câmera na Ponte alle Grazie à noite, filmado em terceira pessoa. Roupa e porte batem com o Diego do Reel de Amsterdam, mas **a identidade não foi confirmada**. O Diego precisa confirmar que é ele; se não for, o gancho troca.
- No áudio do clipe ele conta "um, dois, três e pá", e dá um passinho no começo; a entrada em 0,60 s pula a pose do início. O áudio não entra (faixa muda).
- O texto do gancho fica no topo (y 289–598), acima da cabeça dele.

## Comida

**Nenhuma entrou.** O pedido pede até 2 comidas com preço real e pessoa comendo de verdade.
- O único plano de alguém comendo é a IMG_5658 (28/12, 20h35, restaurante perto de Santa Croce): a mãe do Diego com uma fatia de pizza, rindo. O plano é bom e mostra a pessoa comendo.
- **Não há preço registrado** de comida de Florença: nem no acervo (`acervo/CORTES_DE_CUSTO.md` não tem valor de Florença), nem nas transcrições, nem no carrossel de Florença. Preço não se inventa (CLAUDE.md, 9).
- **Para entrar:** o Diego manda o valor real da pizza (o prato, em euros) e ela entra na REV2 entre os lugares 5 e 6, com 2,5 s. O vídeo passa a 36,5 s.

## Padrão de texto (o mesmo da REV6 de Amsterdam)

| Elemento | Fonte | Tamanho | Cor | Posição |
|---|---|---|---|---|
| Gancho | Montserrat ExtraBold, caixa alta | 84 px | Branco | Topo do bloco em y 290 |
| Linha secundária do gancho | Montserrat SemiBold | 44 px | Branco | Logo abaixo |
| Nome do lugar | Montserrat ExtraBold | 62 px | Branco | Bloco com a base em y 1390 |
| "0 euros" | Montserrat ExtraBold | 72 px | Amarelo Chegada `#FFC21A` (tokens V2, `color.signal.500`) | Abaixo do nome |
| CTA: "Salva pra sua viagem" e "Segue @primeirodiaem" | Montserrat ExtraBold | 62 px | Branco | Bloco com a base em y 1390 |
| CTA: "Toda cidade tem um primeiro dia." | Montserrat SemiBold | 40 px | Branco | Abaixo |

- Centrado em x 540, linhas de até 808 px, dentro de x 72–944 e y 256–1440 (o script confere; medidas em `textos.json`).
- Sem caixa nem fundo; contorno e sombra pretos (CLAUDE.md, 12).
- Cada texto entra e sai no corte. Nada de texto de 28 a 31 s.
- HLG pela BT.2408, branco gráfico em 75% do sinal: Y medido 721, alvo 721.
- "CARA" no feminino (Florença), como pedido.

## Divergências registradas (exceção deste Reel, iguais às de Amsterdam)

1. **Amarelo no meio do Reel.** A regra geral é DS só no CTA (CLAUDE.md, 6). O amarelo nos valores é pedido do Diego para esta série. Não vira regra global.
2. **Tipografia da CTA.** O DS V2 usa Barlow (ausente do repositório, Pendência 1). A CTA segue o pedido do Diego: Montserrat, uma família só.

## Conferência técnica

| Item | Resultado |
|---|---|
| Vídeo | HEVC Main 10, `hvc1`, 1080 × 1920, yuv420p10le, BT.2020 / arib-std-b67 (HLG), 30/1 qps, 1020 quadros |
| Áudio | AAC 48 kHz estéreo, pico −91 dB (mudo) |
| Duração | 34,000 s |
| Branco do texto | Y 721 (alvo 721) |
| Folha de quadros | `qa_frames/cortes.jpg` (SDR): todos os cortes conferidos, texto legível |

## O que dá para trocar

| Item | Hoje | Alternativa |
|---|---|---|
| Número de lugares | 10 | Até 12, com Torre San Niccolò fora (tremida e paga) |
| Gancho | Noite, na Ponte alle Grazie | Um plano de dia, se houver outro do Diego andando |
| Texto do gancho | No topo | Mais baixo, se a cabeça dele não ficar coberta |
| Rótulo do Arno | "Pôr do sol no Arno" | "Ponte alla Carraia", se o Diego confirmar a ponte |
| Duomo/Signoria | 3 cortes de cada | Trocar um por outro lugar, se o Diego lembrar de algo filmado (ex.: Santa Croce por fora) |

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_florenca-gratis_rev1.mp4` | 34,00 s, 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa muda, texto gravado (fora do git: cota de LFS esgotada) |
| `reel_florenca-gratis_rev1_previa.mp4` | Prévia leve (540 × 960, HLG; fora do git) |
| `tempos.json` | Cortes, entradas, recortes e medidas de tremor e correção |
| `textos.json` | Cada texto: tempo, linhas, tamanho e caixa em px |
| `qa_frames/cortes.jpg` | Um quadro de cada texto (SDR) |
| `qa_frames/texto_*.png` | Camadas de texto em PNG transparente 1080 × 1920 |

Scripts: `../scripts/reel_rev1.py` (cortes, sem texto) e `../scripts/texto_rev1.py` (texto), rodando de dentro de `reels/florenca-gratis/`.
