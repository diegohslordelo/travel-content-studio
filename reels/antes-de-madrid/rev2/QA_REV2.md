# QA · REV2 · Reel "Esse é o vídeo que eu queria ter visto antes de viajar para Madrid"

A REV2 parte da REV1 (`../rev1/QA_REV1.md`). Valem as decisões da REV1, exceto as duas mudanças abaixo, que o Diego pediu em 10/12/2026: "remova o keen" e "a legenda, quando eu falo das comidas, croquete, frango etc., tá trêmula […] mexendo pra cima e pra baixo".

**Entrega:** `reel_antes-de-madrid_rev2.mp4` (+ `_previa`, capa, `qa_frames/`), com as legendas das 3 plataformas em `../legenda_post.md`. Medições em `../_tmp/conferir.json` e `../_tmp/estab_texto_rev2.json`.

| Item | Valor |
|---|---|
| Duração | 65,42 s |
| Formato | 1080 × 1920, 24 qps |
| Loudness | −14,1 LUFS |
| Pico | −1,4 dBTP |
| Áudio | voz e efeitos, sem música (o Diego põe a música no app) |

Não mudaram: voz, cortes, imagens, texto, ordem e CTA (seção 2, comparação quadro a quadro).

O detector automático de cortes do `conferir` acha 25 dos 32 cortes. Os 7 que ele não acha são trocas entre planos parecidos (palácio → palácio) e os 3 chicotes, que não têm corte seco. Como a imagem é a mesma da REV1 fora do texto, os cortes estão nos mesmos quadros.

## 1. Keen removido

- O `keen` do fim do gancho saiu, a pedido do Diego **só para este Reel**. A regra geral (CLAUDE.md, 12, "Som do fim do gancho") não muda.
- O corte do gancho (3,00 s) fica sem som de transição. Os outros efeitos da REV1 continuam com os mesmos tempos e volumes:

| Momento | Som | Volume |
|---|---|---|
| Chicote para as dicas 1, 2 e 3 | `PDX_swish` | −6 dB |
| GRÁTIS e € 0 em tela cheia | `PDX_impacto` | −4 dB |
| Entra a lousa do menu del día | `PDX_pagina` | −8 dB |
| Virada "Mas tem um detalhe" | `PDX_riser` | −6 dB |
| Placa do CTA | `clack` (DS) | −6 dB |

## 2. Texto trêmulo: duas causas, as duas corrigidas

**Como foi medido:** o vídeo foi renderizado só com o texto, sobre fundo preto (`_tmp/props_so_texto.json`). Em seguida, `scripts/estab_texto.py` mediu, quadro a quadro, a caixa dos pixels claros de cada elemento: 18 rótulos, as 5 etapas do gancho e os 90 grupos de legenda. A medição vale enquanto o conteúdo do elemento não muda e começa depois da animação de entrada. O certo é variação zero.

| Causa | Onde aparecia | Medido na REV1 | Correção | REV2 |
|---|---|---|---|---|
| Render com 4 abas do navegador em paralelo: algumas abas montavam a linha com a métrica de outra fonte | **Rótulos** (CROQUETE, PAPAS BRAVAS, TORTILHA, **FRANGO**, além dos outros) | o rótulo pulava **36 a 43 px** para baixo e para cima entre um quadro e outro | render com uma aba só (`--concurrency=1` em `scripts/reel.py`) | **0 px** em todos os 18 rótulos e no gancho |
| A palavra dita subia 3 px, e o grupo entrava crescendo de 94% a 100% | **Legenda**, mais visível nas falas rápidas (a lista de comidas) | **3 a 4 px** de sobe e desce a cada palavra | a legenda fica parada: o grupo só aparece (opacidade, 0,12 s) e a palavra só muda de cor (`ReelAntesMadrid.tsx`) | **0 px** de deslocamento |

- **Leitura da legenda na REV2:** 89 dos 90 grupos variam no máximo 1 px. Esse 1 px é a borda da letra mudando de branco para âmbar, não deslocamento. O grupo "De segunda a sexta" mede 4 px porque a faixa da semana (SEG→SEX) acende dentro da mesma área; a legenda em si fica parada.
- **Comparação REV1 × REV2, quadro a quadro:** fora do texto, a imagem é a mesma (diferença média de 0,3 em 255). A única diferença grande está nos quadros 981 a 1050 (PAPAS BRAVAS, TORTILHA e FRANGO), em 3 de cada 4 quadros: são os quadros em que o rótulo da REV1 estava fora do lugar. Prova visual em `qa_frames/frango_rev1_rev2.jpg` (4 quadros seguidos; em cima a REV1, embaixo a REV2).
- O FRANGO era o pior caso por ficar mais tempo na tela (1,4 s), alternando entre as duas posições.
- O render com uma aba leva cerca de 7 min, contra cerca de 3 min com quatro.
- **Fica:** a palavra continua mudando de branco para âmbar no instante em que é dita (CLAUDE.md, 12).

## 3. Legenda do post: 3 plataformas

`../legenda_post.md` traz o Instagram, o TikTok (com o comentário de crédito para fixar) e o YouTube Shorts (título de 94 caracteres e descrição).

- **Instagram:** as hashtags caíram de 9 para 5 (FORMATOS_REELS.md, 9.6) e o CTA ficou num pedido só.
- **Créditos:** as fotos CC BY e CC BY-SA levam crédito no Instagram, na descrição do Shorts e no comentário fixado do TikTok (FORMATOS_REELS.md, 8.6).

## 4. Pendências (continuam da REV1)

1. **Ouvir a voz inteira**, as junções e os pontos da tabela da seção 1 da REV1. Depois de tirar o keen, confira também se o corte do gancho ficou bom sem som. O Claude não escuta áudio; essa validação é sua.
2. **"Quando eu fui: final de semana"** não bate com o acervo (quinta 19/03 a sábado 21/03; palácio na quinta, às 17h11). Mantenha a fala ou regrave só a f10 (REV1, seção 6, item 1).
3. **Confirmar que os takes de 20h38–20h47** (IMG_3785 a IMG_3797) são do El Tigre.
4. **Conferir no dia de postar** os horários e o preço do palácio no site do Patrimonio Nacional.
