# QA · Reel "Não confie em uma conexão curta na Europa" (EES) · REV1

**Pedido do Diego (23/12/2026):** decupar a gravação da pasta `Ees` do Drive, usando o último take; a maior parte com ele falando e legenda; legenda e gancho no modelo dos outros Reels; a fila real que ele gravou; imagem de apoio só onde ilustra a fala; nenhum filtro.

## Fala usada (segundos em `fonte/fala.mp4`)

Último take completo de cada frase. A gravação tem 185 s; entraram 49 s. A voz não foi acelerada.

| # | Trecho | Texto |
|---|---|---|
| f1 | 6,12–8,88 | Não confie em uma conexão curta na Europa. |
| f2 | 25,26–30,68 | O novo sistema europeu de entrada e saída substituiu os carimbos do passaporte por foto e digital. |
| f3 | 38,92–45,14 | Só que tem um problema nisso aí, é que a fila pode levar mais de 2 horas pra você passar, algumas podendo chegar até 3 horas. |
| f4 | 78,91–87,48 | Eu fui final de março, que era baixa estação, e ainda assim passei 2 horas na fila. Tive que ser chamado por um funcionário da companhia aérea pra poder passar, senão eu ia perder a conexão. |
| f5 | 115,53–119,79 | Só que o pico começa hoje, na alta estação, com quase 25 mil voos na Europa por dia. |
| f6 | 130,85–134,76 | Ou seja, se você tem uma conexão curta, você corre um risco real de perder o voo. |
| f7 | 150,02–155,74 | O pulo do gato aqui é deixar pelo menos 3 horas de conexão no primeiro aeroporto europeu, com tudo na mesma reserva. |
| f8 | 162,37–170,02 | Se você já comprou uma conexão curta e não está atrelado na mesma reserva, eu te aconselho a falar com a companhia aérea antes de você viajar e não deixar pra resolver na fila. |
| f9 | 177,42–182,00 | Manda esse vídeo pra quem vai pra Europa na alta estação, e me segue aqui se você gosta de dicas de viagens. |

## Imagens de apoio (o resto é o Diego em tela cheia)

| Tempo | Clipe | Fala |
|---|---|---|
| 0,00–2,77 | `IMG_0456` (fila), de 2,95 s | gancho |
| 16,40–18,37 | `IMG_0456` (fila), de 0,05 s, outro trecho | "e ainda assim passei 2 horas na fila" |
| 20,93–23,00 | `IMG_0457` (avião no pátio) | "pra poder passar, senão eu ia perder a conexão" |
| 24,80–27,27 | `IMG_0461` (asa em voo) | "com quase 25 mil voos na Europa por dia" |
| 46,87–50,13 | `IMG_0455` (asa no céu) | CTA, com a placa do DS |

Sem ilustração, animação nem imagem da internet. Não usados: `IMG_0450` (loja do aeroporto), `IMG_0452` (selfie no avião), `IMG_0453` (outra asa).

## Decisões

- **Cor:** HLG 10 bits do iPhone sem conversão (Diego, 19/12/2026, Reel da Bélgica). Branco do texto a 100% do sinal HLG (Paris, REV2), porque a 75% saía cinza. A placa fica no BT.2408.
- **Legenda em y 1180**, e não 1320: na posição do modelo ela caía sobre as mãos dele. Fonte, tamanho e cor são os do modelo.
- **Sons:** `keen` no fim do gancho (CLAUDE.md, 12) e *clack* da placa. Sem música.
- "2 horas", "3 horas" e "25 mil" em número na legenda; "pra" como ele fala.

## Fatos conferidos na web (23/12/2026)

- Esperas acima de 3 horas, conexões perdidas e 25 mil voos por dia entre 21/12 e 10/01: aviso das associações de aeroportos e companhias aéreas, noticiado em 18/12/2026 (traveltourister.com, fonte secundária).
- Média de dezembro de 2025: 26.679 voos por dia (Eurocontrol). O dado de dezembro de 2026 ainda não saiu.
- O "hoje" da fala não bate exatamente com 21/12: o vídeo envelhece rápido.

## A confirmar pelo Diego

1. **Escuta.** O Claude não ouve áudio: transcrição e tempos são automáticos.
2. 22,2 s: "senão **eu** ia perder a conexão". O "eu" é quase inaudível para a transcrição; confirmar a legenda.
3. Volume do `keen` (−6 dB da voz).

## Medições

| Ponto | Resultado |
|---|---|
| Duração | 50,13 s, 1.504 quadros, 30 qps |
| Formato | 1080 × 1920, HEVC Main10, HLG, tag `hvc1`, 55 MB |
| Áudio | −14,1 LUFS, pico −4,7 dBTP |
| Cor, fonte × final | diferença máxima de 1,26/1023, pela compressão. Passa um pouco do alvo de 1/1023 usado na Bélgica; não é visível |
| Tremor das imagens de apoio | de 0,11–0,23 para 0,01–0,03 px por quadro |
| Cortes | nos tempos previstos; nenhum quadro preto |
| Fala do vídeo final | retranscrita: todas as frases completas, na ordem, sem take repetido |
| Conferência visual | quadros com o gancho, as 5 imagens de apoio e o Diego: legenda fora do rosto e legível |

Vídeo fora do git (cota de Git LFS estourada). Para refazer, de dentro de `rev1/`: `python3 scripts/alinhar.py` e `python3 scripts/reel.py props audio textos video previa conferir`.
