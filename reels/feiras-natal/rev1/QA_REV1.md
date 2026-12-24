# QA · Reel "Feiras de Natal na Europa" · REV1 (prévia para aprovação, 24/12/2026)

**Pedido do Diego:** Reel curto (10 s), 1 ou 2 imagens da vila natalina, gancho e lista de cidades com início e fim das feiras, em Montserrat (padrão do Reel Amsterdam grátis REV6).

| Tempo | Imagem | Texto |
|---|---|---|
| 0–2,5 s | foto 5236 (Christmas World, Roma, 25/12/2024) | TÁ NA EUROPA? / NÃO PERDE ESSAS / FEIRAS DE NATAL · Abertas depois do dia 25 |
| 2,5–10 s | foto 5239 (mesma vila) | lista (entra em 1,2 s e fica até o fim) e "Manda pra quem tá na Europa" |

## Datas (consultadas em 24/12/2026)

| Cidade | Feira | Datas | Fonte |
|---|---|---|---|
| Budapeste | Basílica de Santo Estêvão | 13/11 a 01/01 | dailynewshungary.com (secundária; o site oficial não abriu) |
| Paris | Tuileries | 14/11 a 03/01 | paris.fr (oficial) |
| Bruxelas | Plaisirs d'Hiver | 27/11 a 03/01 | plaisirsdhiver.be (oficial) |
| Viena | Schönbrunn | 06/11 a 06/01 | wien.info (oficial) |
| Praga | Praça da Cidade Velha | 28/11 a 06/01 | prague.eu (oficial) |
| Roma | Christmas World, Villa Borghese (paga) | 28/11 a 10/01 | romeing.it (secundária) |

Fora da lista: Madri, Plaza Mayor (até 31/12; dia de abertura divergente entre as fontes) e as feiras alemãs, que em maioria fecham em 23 ou 24/12.

## Decisões e pendências

- Montserrat e amarelo `#FFC21A` no Reel inteiro, CTA incluído: segue o padrão pedido para o Amsterdam grátis, exceção à regra "DS só no CTA".
- Tamanhos menores que os do Amsterdam na lista (cidade 54 px, data 52 px, nome da feira 34 px), para caber cidade e data na mesma linha.
- Fotos sem tratamento, com aproximação lenta de 4 a 5%. Prévia em SDR.
- Som: só o `keen` no fim do gancho, sem música. Ninguém ouviu; o volume é provisório.
- As fotos são de 2024; as datas, da edição 2026/27.
- Vídeo fora do git (cota de LFS). Para refazer: `python3 scripts/reel.py video`.
