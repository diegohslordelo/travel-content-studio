# QA · Reel "Ir pra Amsterdam é muito caro" · REV5 (14/12/2026)

**Veredito: pronto para o Diego pôr o texto e a CTA no Edits.** Continua em aberto o valor da Fabel Friet (6,95 euros: uma porção ou as duas?).

**Pedido do Diego (14/12/2026):** "Troque o vídeo de Marina, coloque ela COMENDO, ela não está comendo aí. Alterne os vídeos de comida, porque tá um seguido do outro. Aí alterne para ficar mais imersivo. E adicione um take também da Museumplein."

A REV5 parte da REV4. O meio passa de 11 para 12 cortes de 2,5 s, e o vídeo passa de 36,5 s para 39,0 s. Os últimos 3 s (36–39 s) continuam livres para a CTA.

## O que mudou

| | REV4 | REV5 |
|---|---|---|
| Fabel Friet | IMG_1817-1 (12,80 s): ela pega a batata e mastiga, mas não se vê a batata entrando na boca | **IMG_1817 (19,00–21,50 s)**: ela abre a boca, a batata entra e ela mastiga. O plano é girado 180° e recortado centrado nela, com fx 0,50. É o trecho mais estável do clipe (tremor medido 1,2–1,3, contra cerca de 2 na REV4) |
| Ordem da comida | Stroopwafel (23,0 s) e Fabel Friet (25,5 s) em sequência | **Fabel Friet no 4º corte (10,5 s)** e **stroopwafel no 10º (25,5 s)**, com seis lugares no meio. O stroopwafel vem logo depois do Mercado Albert Cuyp, onde foi comprado |
| Museumplein | O plano do Rijksmuseum (IMG_1648) tinha o nome "Museumplein" | **Novo corte da Museumplein** (IMG_1394 · 0,10 s; 12/03, 15h53): o espelho d'água, o gramado e o Concertgebouw no fundo, com gente passando. A IMG_1648 volta a se chamar **Rijksmuseum (por fora)** |

## Como a Museumplein foi escolhida

| Plano | Por que ficou ou saiu |
|---|---|
| **IMG_1394**, o eixo da praça até o Concertgebouw | **Ficou.** É a vista clássica da praça. O plano está parado (tremor 0,3). O recorte foi aproximado em 1,5× com fx 0,51 para tirar uma placa de trânsito que entra pela direita a partir de cerca de 2,7 s; o corte termina em 2,6 s |
| IMG_1650, a praça com os quiosques e poças | Viva, mas o prédio do fundo é o Moco Museum (museu pago), e o texto "Museumplein" ficaria ambíguo |
| IMG_1651, os guarda-sóis do quiosque | Mostra um café, não a praça, e treme mais (2,1–2,3) |
| IMG_1649, o espelho d'água vazio | Estável, mas no vertical não dá para identificar o lugar |

A aproximação de 1,5× amplia um recorte de 810 × 1440 do bruto em 4K. Vale olhar a nitidez no celular; se incomodar, a alternativa é a IMG_1650 sem aproximação.

## Fabel Friet

- O plano é dos dois: o Diego está à esquerda no bruto e sai do recorte vertical, que fica só na Marina comendo (CLAUDE.md, 2: cenas dos dois são permitidas em qualquer parte).
- A estabilização bateu no limite da margem (22 px) em alguns quadros. No quadro a quadro não aparece borda.
- **Valor:** o texto continua "6,95 euros", do recibo do vlog. Falta o Diego confirmar se é de uma porção ou das duas.

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_amsterdam-gratis_rev5.mp4` | 39,00 s, 1080 × 1920, 24 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa de áudio muda |
| `reel_amsterdam-gratis_rev5_previa.mp4` | Prévia leve (540 × 960, HLG) |
| `tempos.json` | Cortes, fontes, entradas e texto |
| `qa_frames/cortes.jpg` | Um quadro de cada corte |
| `qa_frames/fabel_comendo_sequencia.jpg` | A Marina comendo, do início ao fim do corte |
| `qa_frames/museumplein_sequencia.jpg` | A Museumplein, do início ao fim do corte |

Script: `../scripts/reel_rev5.py`, que roda de dentro de `reels/amsterdam-gratis/`. Os vídeos não foram para o git porque a cota de Git LFS do repositório acabou; foram enviados direto ao Diego.

## Texto para digitar no Edits

```
0,0–3,0 s    Ir pra Amsterdam é muito caro
3,0–5,5 s    Canais de Amsterdam / 0 euros
5,5–8,0 s    Praça Dam / 0 euros
8,0–10,5 s   Munttoren / 0 euros
10,5–13,0 s  Batata da Fabel Friet / 6,95 euros
13,0–15,5 s  Canais à noite / 0 euros
15,5–18,0 s  Rio Amstel / 0 euros
18,0–20,5 s  Museumplein / 0 euros
20,5–23,0 s  Rijksmuseum (por fora) / 0 euros
23,0–25,5 s  Mercado Albert Cuyp / 0 euros
25,5–28,0 s  Stroopwafel no Albert Cuyp / 3,50 euros
28,0–30,5 s  Vondelpark / 0 euros
30,5–33,0 s  Heineken Experience (por fora) / 0 euros
33,0–36,0 s  (final, sem texto)
36,0–39,0 s  CTA
```

A legenda do post (`../legenda_post.md`) foi atualizada: agora são 10 lugares de graça.
