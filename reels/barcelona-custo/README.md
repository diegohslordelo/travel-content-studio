# Reel · Quanto custa 3 dias em Barcelona

Reel narrado (Trello, formato 04) com a voz do Diego gravada no quarto sobre imagens da viagem a Barcelona. Mesma série dos Reels de custo de Madrid (`reels/madrid-custo/`, branch `claude/dazzling-einstein-p05tjf`) e de Amsterdam (`reels/ams-custo/`, branch `claude/kind-gates-swf1xo`). Padrão de edição do CLAUDE.md, seção 12. DS V2 no CTA e, por pedido do Diego, no placar de dinheiro da versão com placar.

| Arquivo / pasta | O que é |
|---|---|
| `ROTEIRO.md` | Roteiro (2 opções + recomendação), números com fonte, texto de gravação e pendências · 03/12/2026 |
| `rev1/` | **REV1** (03/12/2026): duas versões, com e sem placar de dinheiro, capa, prévias e `QA_REV1.md` |
| `legenda_post.md` | Legenda do Instagram, TikTok e Shorts |
| `edicao.json` | As 16 gravações do Diego: texto gravado, trechos aproveitados (decupagem) e leituras para o alinhamento |
| `cenas.json` | Gancho, as 29 cenas (plano do vlog, entrada, foco, aproximação), mapas, valores, placar, total, CTA e efeitos |
| `dados/` | Mapas prontos (`mapa_espanha.json`, `mapa_bcn.json`), consulta Overpass e cortes de cena do vlog |
| `scripts/` | Pipeline (abaixo) |

## Como refazer (de dentro desta pasta)

1. Baixar do Drive as 16 gravações (`Barcelona/Youtube/Reel`, "Praça Ernesto Lebram [N].m4a"; IDs em `edicao.json`) para `fonte/voz/voz_01.m4a` … `voz_16.m4a` e o master do vlog de Barcelona para `fonte/master/master_bcn.mov`.
2. `python3 scripts/transcrever.py` (Whisper das 16 gravações) → `python3 scripts/cortes.py` (trechos de cada gravação, aparados no silêncio) → `python3 scripts/preparar.py` (voz decupada, `public/voz.wav`) → `python3 scripts/alinhar.py` (palavra a palavra, `_tmp/palavras.json`).
3. `python3 scripts/mapas.py` (só se os mapas mudarem; entradas listadas no próprio script).
4. `python3 scripts/reel.py props`, `broll`, `sons`, `props`, `render`, `master`, `capa`, `quadros`, `conferir` (ou `python3 scripts/reel.py tudo`). `VERSOES=com` ou `VERSOES=sem` renderiza só uma versão.

O componente é `design-system/remotion/src/bcn/ReelBarcelona.tsx` (composição `ReelBarcelona`).

Fora do git: `fonte/` (voz e master baixados do Drive), `_tmp/` e `public/`.
