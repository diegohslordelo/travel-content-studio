# QA · Reel "Natal em Roma" · REV1

**Pedido do Diego (24/12/2026):** Reel narrado com as gravações da pasta `Italia/Roma/Reel/Natal`, centrado no dia 25 e na vila natalina; imagens do acervo, sem tremor; fontes e legenda no padrão dos outros Reels; capa com foto da vila à noite e NATAL EM ROMA.

## Fala usada

Áudios 1, 2, 3, 4 e 6, na ordem. O áudio 5 só tem "Dia 25" (começo falso, refeito no 6). As pausas foram cortadas; a voz não foi acelerada. Tempos em `edicao.json`.

A gravação difere do roteiro escrito. Vale a gravação:

| Roteiro | Gravado |
|---|---|
| "…e o melhor programa do dia 25 foi à noite." | "…e o erro é montar o roteiro como se fosse um dia normal." |
| "dar de cara com a porta fechada" | "vai acabar batendo na porta fechada" |
| fecho da vila | "e valeu a pena demais. Agora, só chega sabendo: …" |

## Imagens (27 cenas, corte seco)

| Tempo | Arquivo | Imagem | Fala |
|---|---|---|---|
| 0,00 | 5240 | vila cheia à noite | gancho |
| 4,03 | 5104 | templo no centro | dia 24 é meio dia |
| 6,67 | 5061 | rua vazia | loja e restaurante fecha cedo |
| 9,03 | 5252 | Coliseu | dia 25, Coliseu |
| 10,37 | 5392 | Praça de São Pedro | Museu do Vaticano |
| 11,70 | 5133 | Piazza Navona | montar o roteiro |
| 13,83 | 5255 | Coliseu de perto | porta fechada |
| 15,73 | 5205 | mirante, pôr do sol | troca o checklist pela cidade |
| 18,20 | 5073 | Fontana di Trevi | museu a céu aberto |
| 19,73 | 5195, 5196 | Piazza del Popolo, árvore | enfeitada; andar sem pressa |
| 22,77 | 5213 | casal de casaco no parque | friozinho |
| 24,47 | 5230 | vila ao entardecer | magia do Natal |
| 27,07 | foto 5232 | réplica da Torre Eiffel | pulo do gato |
| 29,30 | 5226 | letreiro Christmas World | Christmas World |
| 31,10 | 5227 | homem dançando na vila | foi muito bom |
| 33,60 | 5234 | desfile | show, parada |
| 34,80 | 5230 | casa iluminada | casa de Papai Noel |
| 35,93 | foto 5236, 5234 | árvore, elfos | clima de Natal; valeu a pena |
| 39,37 | foto 5229, 5240 | réplica de portal, vila cheia | ingresso cobre a vila |
| 42,13 | 5230, foto 5244 | carruagem de luz, mesa na vila | brinquedo e comidas à parte |
| 44,53 | 5115 | Panteão | dia 25 não é dia de museu |
| 46,73 | 5137 | dança na Navona | viver a cidade |
| 48,17 | foto 5239 | vila à noite + placa do DS | salva e me segue |

Tremor residual: no máximo 0,09 px por quadro.

**Ressalvas de contexto:**
- A imagem de "Museu do Vaticano" é a Praça de São Pedro, não o museu.
- A casa em "casa de Papai Noel" é uma casa da vila; não está confirmado que seja a dele.
- Os planos do Coliseu são de 26/12/2024 e o da Praça de São Pedro, de 27/12/2024. Entram como ilustração do lugar.
- Pessoas da família aparecem (autorizado pelo Diego em 15/10/2026).
- No gancho, "EM ROMA" passa na frente da ponta da árvore. Título e árvore continuam legíveis.

## Decisões

- **Texto:** gancho em Anton; legenda em Inter 800, y 1320, centro em x 540, palavra acesa em âmbar. Sombra só nas letras.
- **Cor:** vídeos em HLG 10 bits do iPhone, sem tratamento nem conversão (Diego, 19/12/2026). As fotos entram pela conversão técnica BT.2408.
- **Sons:** `keen` no fim do gancho e *clack* da placa. Sem música.
- **DS V2** só no CTA (placa ME SEGUE AQUI / PRIMEIRO DIA).
- "meio dia" sem hífen: é meio período, não 12h.
- **Remotion:** composição nova `Natal` (`design-system/remotion/src/natal/`) e as 3 fontes que os últimos Reels já usavam em outros branches.

## Fatos conferidos na web (24/12/2026)

| Fala ou legenda | Situação |
|---|---|
| Coliseu fecha em 25/12/2026 | confirmado: turismoroma.it/it/node/181241 |
| Museus Vaticanos fecham em 25/12 | confirmado para 2025 (turismoroma.it/it/node/166968); sem página de 2026 encontrada |
| Vila abre em 25/12 das 14h às 20h | informado pelo Diego; achado em uma só fonte. O site oficial (christmasworld.net) não abriu daqui. A legenda manda conferir |
| Ingresso cobre vila e shows; brinquedo e comida à parte | confirmado em mais de um site (romeing.it, entre outros) |
| Dia 24: loja e restaurante fecham cedo | experiência do Diego; o Coliseu tem horário regular no dia 24 |

## Escuta pendente (Diego)

O Claude não ouve áudio. Conferir:

1. **0–5 s:** volume do gancho (a frase foi reduzida em 6 dB para igualar às outras) e do `keen`.
2. **Voz em geral:** a redução de ruído (75%) não pode soar metálica.
3. **39,4 s:** "Agora, só chega sabendo: o ingresso…". Na conferência do vídeo final, a transcrição automática ouviu "só chega a saber, no ingresso".
4. **49–51 s:** "tem **um** primeiro dia". A transcrição ouviu "o"; a legenda diz "um".

## Medições

| Ponto | Resultado |
|---|---|
| Duração | 53,07 s, 1.592 quadros, 30 qps |
| Formato | 1080 × 1920, HEVC Main10, HLG, tag `hvc1` |
| Áudio | −14,1 LUFS, pico −4,7 dBTP |
| Cor, cena × final | diferença máxima de 0,36/1023, no mesmo quadro |
| Quadros pretos ou congelados | nenhum |
| Fala do vídeo final | retranscrita: todas as frases completas, na ordem |
| Legenda | sem buraco entre grupos; linha mais larga com 736 px |

Quadros em `qa_frames/`. Vídeo fora do git (cota de Git LFS estourada), entregue pela conversa. Para refazer, de dentro de `rev1/`: `python3 scripts/alinhar.py`, `python3 scripts/reel.py props audio textos cenas_video video previa conferir` e `python3 scripts/capa.py`. A lista de arquivos do Drive está em `../fontes_drive.tsv`.
