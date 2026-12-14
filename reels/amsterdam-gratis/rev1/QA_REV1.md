# QA · Reel "Ir pra Amsterdam é muito caro" · REV1 (14/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits.**

**Pedido do Diego (14/12/2026):** "Monte exatamente o mesmo reels, no mesmo formato, com pontos turísticos de Amsterdam. Não coloque os que eu paguei. Se for colocar, coloque só a fachada."

"Mesmo formato" = o Reel de Roma, REV1 (`../../roma-gratis/rev1/QA_REV1.md`), que segue o de Barcelona, REV3:
- gancho de 3 s com o Diego andando em terceira pessoa;
- 9 lugares de graça, 2,5 s cada;
- take final geral de 3 s;
- sem som, sem `keen` e sem música;
- sem texto gravado: o texto entra no Edits, com as fontes do app;
- cor da filmagem: HEVC 10 bits, HLG / BT.2020, sem conversão nem ajuste.

**O que foi pago na viagem:** a Casa de Anne Frank e o Heineken Experience (`../../ams-yt/rev3/DESCRICAO_YOUTUBE_REV3.md`).
- A Heineken entra **só pela fachada**, filmada da rua.
- A Casa de Anne Frank ficou de fora (explicado em Observações).

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_amsterdam-gratis_rev1.mp4` | Reel, 28,50 s |
| `reel_amsterdam-gratis_rev1_previa.mp4` | Prévia leve (540 × 960, HLG) |
| `tempos.json` | Cortes, fontes, entradas e texto |
| `qa_frames/cortes.jpg` | Quadros do gancho, de cada lugar e do final. Foram convertidos para SDR só para visualizar aqui |

**Formato:**
- 1080 × 1920, HEVC Main 10, HLG, BT.2020, tag `hvc1`, faixa de áudio muda.
- **24 qps**, a taxa dos brutos de Amsterdam. Roma saiu em 30 qps porque os brutos de lá eram de 30. Converter 24 para 30 repetiria quadros e daria engasgo.
- Script: `../scripts/reel.py`, que roda de dentro de `reels/amsterdam-gratis/`.

**Uma versão só:** no acervo de Amsterdam há um único take do Diego andando em terceira pessoa (IMG_1722). Os outros planos dele são selfies. Por isso não há versão B, como houve em Roma.

**Material:** só vídeos do Diego, de Amsterdam (12 a 14/03/2026). Não precisou de foto nem de imagem da internet.
- **De onde vieram:** 22 clipes candidatos foram baixados do Drive (`Youtube/Amsterdam`) para `fonte/`, fora do git. Os IDs estão em `../fontes_drive.tsv`, com a coluna `usado`.
- **Lugar de cada clipe:** saiu do GPS de `acervo/amsterdam/indice.tsv`, conferido nas 28 folhas de contato dos 333 clipes com 3,5 s ou mais.

## Linha do tempo

| Tempo (s) | Corte | Fonte · entrada | Gravado em |
|---|---|---|---|
| 0,00–3,00 | **Gancho:** o Diego andando de costas na ponte de ferro do Vondelpark | IMG_1722 · 8,00 | 13/03 14h45 |
| 3,00–5,50 | Canal com barco vindo na direção da câmera, perto do Koningsplein | IMG_1794 · 2,00 | 13/03 16h07 |
| 5,50–8,00 | Praça Dam: Palácio Real, com a câmera descendo da cúpula para a fachada | IMG_1421 · 4,50 | 12/03 17h09 |
| 8,00–10,50 | Bloemenmarkt: barraca de bulbos e souvenirs | IMG_1795 · 0,50 | 13/03 16h10 |
| 10,50–13,00 | Munttoren, a torre do relógio | IMG_1482 · 0,00 | 12/03 18h54 |
| 13,00–15,50 | Rio Amstel: casas tortas na margem e barcos-casa | IMG_1403 · 3,00 | 12/03 16h27 |
| 15,50–18,00 | Rijksmuseum, a fachada vista da Museumplein (aproximação de 1,15×) | IMG_1648 · 1,50 | 13/03 13h02 |
| 18,00–20,50 | Vondelpark: lago com chafariz | IMG_1734 · 1,00 | 13/03 14h57 |
| 20,50–23,00 | Mercado Albert Cuyp | IMG_1581 · 0,00 | 13/03 12h00 |
| 23,00–25,50 | Heineken Experience, a fachada com o letreiro | IMG_2044 · 2,00 | 14/03 16h57 |
| 25,50–28,50 | **Final:** canal ao entardecer, céu rosa, torre de igreja ao fundo e barco passando (plano vertical) | IMG_2068 · 0,00 | 14/03 18h53 |

**Como os trechos foram escolhidos:**
- O tremor foi medido em cada clipe (correlação de fase) e, em cada um, entrou a janela mais estável em que o lugar aparece inteiro.
- Depois veio a mesma estabilização por translação de Roma.

**Clipes horizontais:** quase todos os brutos são 3840 × 2160. O recorte 9:16 (1216 px de largura) foi posicionado em cada lugar pelo foco horizontal `fx` do script.

**Ajustes feitos na conferência:**
- **Praça Dam:** a 1ª escolha foi o palácio iluminado à noite (IMG_2088), mas o recorte vertical cortava a cúpula no alto. Foi trocado pelo plano de dia (IMG_1421), em que a cúpula aparece.
- **Rijksmuseum:** o prédio ficava pequeno sob muito céu. Ganhou aproximação de 1,15× e o recorte desceu.

## Texto para digitar no Edits

```
0,0–3,0 s    Ir pra Amsterdam é muito caro
3,0–5,5 s    Canais de Amsterdam / 0 euros
5,5–8,0 s    Praça Dam / 0 euros
8,0–10,5 s   Bloemenmarkt (mercado das flores) / 0 euros
10,5–13,0 s  Munttoren / 0 euros
13,0–15,5 s  Rio Amstel / 0 euros
15,5–18,0 s  Rijksmuseum (por fora) / 0 euros
18,0–20,5 s  Vondelpark / 0 euros
20,5–23,0 s  Mercado Albert Cuyp / 0 euros
23,0–25,5 s  Heineken Experience (por fora) / 0 euros
25,5–28,5 s  (final, sem texto ou com o que o Diego quiser)
```

## Fatos conferidos (14/12/2026)

| Item | Por que o texto é esse | Fonte |
|---|---|---|
| Heineken Experience **(por fora)** | O Diego pagou. O ingresso padrão custa a partir de 24,95 €; da rua, a fachada é grátis | [Platinumlist](https://amsterdam.platinumlist.net/event-tickets/heineken-experience-entry-ticket), [Holland Explorer](https://holland-explorer.com/heineken-experience/) |
| Rijksmuseum **(por fora)** | O ingresso de adulto custa 25 € (on-line, com horário marcado); até 18 anos é grátis. A Museumplein e a passagem sob o prédio são públicas | [Rijksmuseum, horários e preços](https://www.rijksmuseum.nl/en/general-information/opening-hours-and-prices), [Art Visit Guide](https://www.artvisitguide.com/rijksmuseum-tickets-guide/) |
| Bloemenmarkt | Não se paga para entrar nem para andar pelas barracas. Fica no Singel, entre o Koningsplein e o Muntplein, desde 1862 | [Time Out](https://www.timeout.com/amsterdam/en/shops/bloemenmarkt-flower-market), [Frommer's](https://www.frommers.com/destinations/amsterdam/shopping/bloemenmarkt-flower-market) |
| Praça Dam | É uma praça pública. O Palácio Real tem ingresso para entrar, mas o texto fala da praça e o vídeo só mostra o lado de fora | Conhecimento geral |
| Canais, Munttoren, Rio Amstel, Vondelpark, Albert Cuyp | Canais, torre vista da rua, rio, parque e mercado de rua: espaços públicos | Conhecimento geral |

## Observações

- **Casa de Anne Frank ficou de fora.** O Diego pagou a entrada, então só caberia a fachada. Os planos de fora não deixam reconhecer o lugar:
  - IMG_1556 é a parede de tijolos filmada de baixo para cima e treme;
  - IMG_1555 é só a porta verde, com uma placa pequena.

  Se o Diego quiser a Casa mesmo assim, ela troca com o Rio Amstel ou a Munttoren, com o texto "Casa de Anne Frank (por fora) / 0 euros".
- **Rio Amstel:** um branch antigo (`claude/reel-amsterdam-primeiro-dia`) chama este trecho de "casas dançantes". O GPS da IMG_1403 (52,3674 N, 4,8960 L) aponta para o Amstel, a uns 900 m da Damrak, onde ficam as casas dançantes mais conhecidas. Por isso o texto diz "Rio Amstel".
- **Canal do 1º lugar:** o GPS fica entre o Herengracht e o Singel, perto do Koningsplein. O texto não diz o nome do canal para não arriscar errar.
- **Gancho:** a câmera acompanha o Diego. Em alguns quadros a estabilização chega ao limite da margem (22 px): o movimento de andar fica.
- **Praça Dam, Munttoren, Amstel e Rijksmuseum** também chegam ao limite da margem em alguns quadros, porque a câmera mexe (descida da cúpula, panorâmicas).
- **Movimento:** foi conferido por quadros soltos (`qa_frames/cortes.jpg`) e pela medida de tremor, não assistindo ao vídeo. Vale o Diego olhar esses quatro cortes e o gancho na prévia.
- **Pessoas:** a Marina não aparece. Desconhecidos aparecem ao fundo em Dam, Rijksmuseum, Albert Cuyp e Heineken.
- **Hora da gravação:** a do arquivo (`acervo/amsterdam/indice.tsv`).
