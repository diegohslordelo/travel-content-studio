# Reel "Amsterdam não te quer lá" · roteiro (rascunho, aguarda aprovação do Diego)

**Base** (pedido do Diego, 22/12/2026: só o Reel da Disney e a Sofia): formato Narrado, estrutura AIDA, voz gravada no quarto sobre imagens da viagem (12 a 14/03/2026), padrão do Reel da Disney REV2 (branch `claude/new-session-a5toxu`, `reels/disney-atracoes/`). As listas do Trello não foram usadas.

**Duração:** ≈ 43 s (173 palavras no ritmo da voz decupada da Disney, 4,2 palavras/s, + 1,6 s de cauda). A Sofia estima 69 s num ritmo de 150 palavras/min.

**Sinal que favorece:** envio para quem vai a Amsterdam e retenção pela lista de motivos.

## Texto para gravar

Um arquivo por bloco, como na Disney. No quarto, sem acelerar, com um segundo de silêncio no começo e no fim de cada arquivo.

```
01  Amsterdam não te quer lá.

02  A prefeitura fez até anúncio mandando britânico farrista ficar longe. E nós fomos, com dois casacos e um sonho.

03  Vem comigo ver o que essa cidade faz pra te botar pra correr.

04  Primeiro, o bolso: a taxa de turista é doze e meio por cento da diária, a maior da Europa. E em 2027 vai pra dezesseis.

05  Hotel novo, só se outro fechar.

06  Maconha na rua no centro antigo pode dar multa de cem euros.

07  Na Red Light, nem tour guiado pode. A gente passou lá bem rápido.

08  Aí vêm as bicicletas, muita bicicleta, e você atravessa com medo de ser atropelado.

09  E se a prefeitura não te expulsar, o frio tenta: onze graus com sensação de três.

10  Confesso que a cidade me ganhou mesmo assim, e eu entendo ela querer sossego.

11  Se você vai pra bagunçar, fica em casa. Se vai pra conhecer, pode ir: leva casaco, que Amsterdam é linda demais.

12  Se você gostou desse vídeo, me segue aí para mais dicas e roteiros de viagem.
```

## Roteiro de montagem

Os tempos são estimativas; os reais saem do alinhamento da voz. As imagens são a indicação do que procurar no acervo: ninguém conferiu os planos nas folhas de contato.

| # | Tempo (s) | Fala (resumo) | Imagem | Entrada e som |
|---|---|---|---|---|
| 01 | 0,0–2,0 | gancho | Canal com casas tortas no fim de tarde, o plano mais forte e estável. Texto garrafal: `AMSTERDAM / NÃO TE / QUER LÁ.` | início; `keen` com o pico no corte do fim |
| 02 | 2,0–6,7 | anúncio + casacos | Praça Dam cheia; corte em "nós fomos" para vocês dois agasalhados (procurar `D7785D07…mp4`, o dos dois casacos) | corte seco |
| 03 | 6,7–9,8 | "Vem comigo" | Marina ou você andando à beira do canal e olhando para a câmera | corte seco |
| 04 | 9,8–15,5 | taxa | Fachada e entrada do hotel (perto de `IMG_1390`); em "maior da Europa", multidão no centro | corte seco |
| 05 | 15,5–17,5 | hotel | Fachada de hotel; o quadro congela em "fechar" | corte seco; `PDX_obturador` |
| 06 | 17,5–20,1 | maconha | Fachada de coffeeshop ou rua do centro antigo | corte seco |
| 07 | 20,1–23,2 | Red Light | Canal com as luzes vermelhas, de longe, sem janelas nem pessoas identificáveis | corte seco |
| 08 | 23,2–26,5 | bicicletas | Bicicletas cruzando a tela (perto de `IMG_1440`) | corte seco |
| 09 | 26,5–30,1 | frio | Vocês encolhidos no frio; em "onze graus", o guarda-chuva (`IMG_1536` a `1538`) | chicote; `PDX_swish` |
| 10 | 30,1–33,4 | confissão | O canal mais bonito, plano parado | corte seco |
| 11 | 33,4–38,4 | conselho | "fica em casa": rua à noite; "pode ir": vocês andando de casaco | corte seco |
| 12 | 38,4–43,6 | CTA | Volta ao quadro do gancho (loop). Placa `SEGUE O PERFIL / @PRIMEIRODIAEM` em "segue" | corte seco; *clack* da placa |

## Padrão de edição (Reel da Disney)

- 1080 × 1920, 30 fps. Cenas de 2 a 3 s; bloco maior que 3 s ganha duas imagens.
- Voz decupada no silêncio, sem acelerar. 0,30 s depois do gancho.
- Gancho em Anton, x 72, uma linha por vez na palavra, a última em âmbar.
- Legenda Inter 800, 66 px, x 540, y 1320: entra branca e cada palavra fica âmbar (`#E0AE5C`) quando é dita.
- Corte seco na palavra. Só dois efeitos: o congelamento no bloco 05 e o chicote no 09.
- Efeitos a −6 dB da voz (obturador a −8 dB). Sem música. Master −14 LUFS, pico ≤ −1 dBTP.
- Sem grade, filtro, grão ou degradê. HLG → SDR: Reinhard, `npl=203`. Recorte estabilizado.

## Fatos e fontes (conferidos em 22/12/2026)

| Fala | Fonte | Observação |
|---|---|---|
| Anúncio para britânico ficar longe | [DutchNews, 28/03/2023](https://www.dutchnews.nl/2023/03/young-british-men-after-a-wild-time-told-to-stay-away-from-amsterdam/) | Campanha "Stay Away", voltada a homens britânicos de 18 a 35 anos |
| Taxa de 12,5%, a maior da Europa | [DutchNews, 28/09/2023](https://dutchnews.nl/2023/09/amsterdam-tourist-tax-to-hit-12-5-the-highest-in-the-eu) | "A maior" é declaração da secretária de finanças da cidade, sem ranking conferido |
| 16% em 2027 | [NL Times, 12/11/2026](https://nltimes.nl/2026/11/12/amsterdam-approves-sharp-tourist-tax-increase-despite-objections-businesses) | Aprovado no orçamento de 2027. O vídeo da viagem é de março de 2026, com 12,5% |
| Hotel novo só se outro fechar | [DutchNews, 18/04/2024](https://www.dutchnews.nl/2024/04/amsterdam-toughens-up-new-hotel-ban-takes-it-city-wide/) | Havia 26 projetos já licenciados que seguiram |
| Maconha na rua: € 100 | [I amsterdam, 27/02/2025](https://www.iamsterdam.com/en/travel-stay/sex-and-drugs-in-amsterdam) | No centro antigo (Red Light, Nieuwmarkt, Dam) |
| Tour guiado proibido na Red Light | mesma página do I amsterdam | A página diz "official guided tours" |
| Bicicletas, frio, Red Light "bem rápido" | falas do dia (`acervo/amsterdam`, `IMG_1440`, `1516`, `1518`) | Transcrição automática: confirmar de ouvido |

## Confirmar antes de gravar

1. "Onze graus com sensação de três" é o que a transcrição automática ouviu em `IMG_1516`, na noite de 12/03.
2. Os dois casacos: a fala está numa exportação (`D7785D07…mp4`), sem data confiável.
