# QA · Reel "Ir pra Amsterdam é muito caro" · REV3 (14/12/2026)

**Veredito: pronto para o Diego pôr o texto e a CTA no Edits.** Há dois pontos para ele confirmar (ver "A confirmar").

**Pedido do Diego (14/12/2026), sobre a REV1 vista no celular (print da Munttoren aos 0:11):**
1. "Adicione um take dos canais à noite."
2. "Esse momento do vídeo aí ficou torto, mude esse take; se não tiver outro do mesmo lugar, remova." (Munttoren)
3. "Coloque um take comendo o stroopwafel no Albert Cuyp."
4. "E um take da gente comendo a Fabel Friet."
5. "Remova o mercado das flores."
6. "Coloque a Museumplein."

A REV3 parte da REV2 e mantém os 3 s livres no fim para a CTA.

## O que mudou

| Pedido | O que foi feito |
|---|---|
| Munttoren torta | A IMG_1482 (câmera inclinada) saiu. Entrou a IMG_1481, do mesmo lugar, com a torre reta no começo. Perto do fim dos 2,5 s a torre inclina um pouco, porque a câmera vira para a direita e para cima |
| Canais à noite | Entrou a IMG_2078 (14/03, 19h22, céu azul-escuro): a câmera desce das árvores para o canal com as luzes e os barcos. Aproximação de 1,2× e recorte mais baixo, para o canal ocupar a metade de baixo |
| Stroopwafel no Albert Cuyp | Entrou a IMG_1615-1: o Diego comendo o stroopwafel no mercado, com as barracas atrás |
| Fabel Friet | Entrou a IMG_1817: o Diego comendo a batata da Fabel Friet na beira do canal; da Marina aparece só a mão. O arquivo foi gravado de cabeça para baixo e é girado 180° antes do recorte |
| Bloemenmarkt | Saiu |
| Museumplein | O plano do Rijksmuseum (IMG_1648) é filmado da Museumplein. Ele ficou e o texto virou "Museumplein" |

## Linha do tempo

| Tempo (s) | Corte | Fonte · entrada | Gravado em |
|---|---|---|---|
| 0,00–3,00 | **Gancho:** o Diego andando de costas na ponte do Vondelpark | IMG_1722 · 8,00 | 13/03 14h45 |
| 3,00–5,50 | Canal com barco, perto do Koningsplein | IMG_1794 · 2,00 | 13/03 16h07 |
| 5,50–8,00 | Praça Dam, com o Palácio Real | IMG_1421 · 4,50 | 12/03 17h09 |
| 8,00–10,50 | Munttoren (**nova**) | IMG_1481 · 0,00 | 12/03 18h54 |
| 10,50–13,00 | Canais à noite (**novo**) | IMG_2078 · 2,70 | 14/03 19h22 |
| 13,00–15,50 | Rio Amstel | IMG_1403 · 3,00 | 12/03 16h27 |
| 15,50–18,00 | Museumplein, com o Rijksmuseum | IMG_1648 · 1,50 | 13/03 13h02 |
| 18,00–20,50 | Vondelpark: lago com chafariz | IMG_1734 · 1,00 | 13/03 14h57 |
| 20,50–23,00 | Mercado Albert Cuyp | IMG_1581 · 0,00 | 13/03 12h00 |
| 23,00–25,50 | Stroopwafel no Albert Cuyp (**novo**) | IMG_1615-1 · 1,50 | 13/03 12h33 |
| 25,50–28,00 | Batata da Fabel Friet (**novo**) | IMG_1817 · 31,50 | 13/03 17h35 |
| 28,00–30,50 | Heineken Experience, a fachada | IMG_2044 · 2,00 | 14/03 16h57 |
| 30,50–36,50 | **Final:** canal ao entardecer. **CTA de 33,5 a 36,5 s** | IMG_2068 · 0,00 | 14/03 18h53 |

**Duração:** 36,50 s.

**Formato:** 1080 × 1920, 24 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa de áudio muda.

**Script:** `../scripts/reel_rev3.py`, que roda de dentro de `reels/amsterdam-gratis/`. Os novos brutos estão em `../fontes_drive.tsv`.

**Ordem:**
- A noite entra depois da Munttoren, que foi gravada no fim da tarde. Assim ela não encosta no canal do entardecer do final, que seria um canal logo atrás do outro.
- As duas comidas ficam juntas, depois do Albert Cuyp. O stroopwafel é do mesmo mercado.

## Texto para digitar no Edits

```
0,0–3,0 s    Ir pra Amsterdam é muito caro
3,0–5,5 s    Canais de Amsterdam / 0 euros
5,5–8,0 s    Praça Dam / 0 euros
8,0–10,5 s   Munttoren / 0 euros
10,5–13,0 s  Canais à noite / 0 euros
13,0–15,5 s  Rio Amstel / 0 euros
15,5–18,0 s  Museumplein / 0 euros
18,0–20,5 s  Vondelpark / 0 euros
20,5–23,0 s  Mercado Albert Cuyp / 0 euros
23,0–25,5 s  Stroopwafel no Albert Cuyp / 3,50 euros
25,5–28,0 s  Batata da Fabel Friet / 6,95 euros
28,0–30,5 s  Heineken Experience (por fora) / 0 euros
30,5–33,5 s  (final, sem texto)
33,5–36,5 s  CTA
```

## Valores das comidas

As comidas não são de graça, então o texto traz o valor real da viagem, tirado dos recibos do vlog (`../../ams-yt/rev3/efeitos_rev3.md`). Nenhum valor foi inventado.

| Item | Registro | Texto |
|---|---|---|
| Stroopwafel, Rudi's Original (Albert Cuyp) | € 7,50 no total, "3,50 sem nada e 4 com cobertura" (Diego) | O do Diego no take é sem cobertura: **3,50 euros** |
| Fabel Friet | Recibo de **€ 6,95** (Diego) | **6,95 euros** |

## A confirmar com o Diego

1. **Fabel Friet:** os 6,95 € são de uma porção ou das duas? Na IMG_1817 aparecem duas caixas, a do Diego e a da Marina. Se for o total das duas, o texto deve dizer o valor de uma porção, ou "6,95 euros (2 porções)".
2. **Museumplein:** a suposição foi usar o plano do Rijksmuseum, filmado da própria praça, só com o texto novo. Os outros planos da Museumplein mostram uma área de chão de terra com poças e quiosques (IMG_1650, IMG_1651), ou o espelho d'água vazio (IMG_1649). Nenhum mostra que é a Museumplein. Se o Diego quiser os dois itens separados ("Rijksmuseum (por fora)" e "Museumplein"), o melhor destes três entra como 12º lugar.

## Observações

- **"Da gente comendo" a Fabel Friet:** no plano, o Diego e a Marina estão lado a lado num quadro horizontal. No recorte vertical (9:16) não cabem os dois rostos, em nenhum trecho do clipe de 40 s. Ficou o Diego comendo a batata, com a mão da Marina e a caixa dela no canto. A IMG_1817-1, que é o recorte vertical do próprio iPhone, mostra só a Marina.
- **Canais à noite:** a IMG_1530 e a IMG_1531 (árvores com luzinhas, 21h40) são mais "noite". Mas no recorte vertical as árvores tapam o canal, e a 1531 treme mais. Por isso ficou a IMG_2078.
- **Movimento:** a Munttoren e os canais à noite têm a câmera mexendo (panorâmica e descida). A estabilização mantém o movimento e chega ao limite da margem em alguns quadros. Conferido por quadros soltos (`qa_frames/`), não assistindo. Vale o Diego olhar esses dois cortes no celular.
- **Pessoas:** a Marina aparece só pela mão e pela caixa da batata, na Fabel Friet.
