# Reel · Quanto custa 3 dias em Barcelona

Reel narrado (Trello, formato 04) com a voz do Diego gravada no quarto sobre imagens da viagem a Barcelona. Mesma série dos Reels de custo de Madrid (`reels/madrid-custo/`, branch `claude/dazzling-einstein-p05tjf`) e de Amsterdam (`reels/ams-custo/`, branch `claude/kind-gates-swf1xo`). Padrão de edição do CLAUDE.md, seção 12. DS V2 no CTA e, por pedido do Diego, no placar de dinheiro da versão com placar.

| Arquivo / pasta | O que é |
|---|---|
| `ROTEIRO.md` | Roteiro (2 opções + recomendação), números com fonte, texto de gravação e pendências · 03/12/2026 |
| `rev1/` | **REV1** (03/12/2026): duas versões, com e sem placar de dinheiro, capa, prévias e `QA_REV1.md` |
| `rev2/` | **REV2** (04/12/2026): sem a frase repetida (f03) e três versões com placar, original (79,40 s), acelerada (60,00 s) e com cortes (62,57 s), capa, prévias e `QA_REV2.md` |
| `rev3/` | **REV3** (04/12/2026): 11 planos trocados por planos mais abertos e estáveis (clipes brutos do Drive escolhidos pelas folhas de contato), em duas versões com placar, completa (79,40 s) e com cortes (62,57 s), capa, prévias e `QA_REV3.md` |
| `rev4/` | **REV4** (04/12/2026): a voz da REV3 sem espaço entre as falas e sem as pausas de respiração, sem cortar palavra (`scripts/aperto.py`), nas mesmas duas versões com placar, capa, prévias e `QA_REV4.md` |
| `legenda_post.md` | Legenda do Instagram, TikTok e Shorts |
| `edicao.json` | As 16 gravações do Diego: texto gravado, trechos aproveitados (decupagem) e leituras para o alinhamento; a f03 em `falas_fora` e as variantes da REV2 em `variantes` |
| `cenas.json` | Gancho, as cenas (28 desde a REV2; as variantes em `variantes`) (plano do vlog ou, desde a REV3, clipe bruto do Drive; entrada, foco, aproximação), mapas, valores, placar, total, CTA e efeitos |
| `dados/` | Mapas prontos (`mapa_espanha.json`, `mapa_bcn.json`), consulta Overpass e cortes de cena do vlog |
| `scripts/` | Pipeline (abaixo) |

## Como refazer (de dentro desta pasta)

1. Baixar do Drive as 16 gravações (`Barcelona/Youtube/Reel`, "Praça Ernesto Lebram [N].m4a"; IDs em `edicao.json`) para `fonte/voz/voz_01.m4a` … `voz_16.m4a`, o master do vlog de Barcelona para `fonte/master/master_bcn.mov` e, desde a REV3, os clipes brutos que o `cenas.json` usa (`video.fonte` = `IMG_xxxx`, pasta `Youtube/Barcelona` do Drive) para `fonte/clipes/IMG_xxxx.MOV`.
2. `python3 scripts/transcrever.py` (Whisper das 16 gravações) → `python3 scripts/cortes.py` (trechos de cada gravação, aparados no silêncio) → `python3 scripts/preparar.py` (voz decupada, `public/<variante>/voz.wav`; desde a REV4, cada trecho é aparado na energia da voz por `scripts/aperto.py`, com os parâmetros em `edicao.json` → `audio.aperto`, e precisa do `_tmp/cortes.json` que o `cortes.py` grava; a folha de QA desses cortes sai de `python3 scripts/qa_voz.py`) → `python3 scripts/alinhar.py` (palavra a palavra, `_tmp/<variante>/palavras.json`).
3. `python3 scripts/mapas.py` (só se os mapas mudarem; entradas listadas no próprio script).
4. `python3 scripts/reel.py props`, `broll`, `sons`, `props`, `render`, `master`, `capa`, `quadros`, `conferir` (ou `python3 scripts/reel.py tudo`). `VERSOES=com` ou `VERSOES=sem` renderiza só uma versão.

**Variantes (REV2):** os passos 2 (de `preparar.py` em diante) e 4 rodam uma vez por variante, com `VARIANTE=original`, `VARIANTE=acelerada` (depois da original: usa as palavras dela) ou `VARIANTE=cortes`. Cada uma escreve em `public/<variante>/` e `_tmp/<variante>/` e sai como `rev2/reel_barcelona-custo_rev2_<variante>_<com|sem>-placar.mp4`. O que cada variante muda está em `edicao.json` e `cenas.json`, chave `variantes` (regras em `scripts/variante.py`). `REV` vale `rev4` por padrão; a REV1 e a REV2 se refazem pelos commits `d70011c` e `3f13302`, e a voz da REV3 com `audio.aperto.ativo = false` (com `REV=rev3`). A REV3 e a REV4 renderizaram só a original (versão completa) e a com cortes, a pedido do Diego.

O componente é `design-system/remotion/src/bcn/ReelBarcelona.tsx` (composição `ReelBarcelona`).

Fora do git: `fonte/` (voz, master e clipes baixados do Drive), `_tmp/` e `public/`.
