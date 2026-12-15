# QA · Reel "Ah, mas Florença é muito cara..." · REV2 (15/12/2026)

**Veredito: ajustar antes de postar.** As pendências da REV1 continuam (`../rev1/QA_REV1.md`): confirmar que quem anda no gancho é o Diego, preço da comida e música no Edits.

**Pedido do Diego (15/12/2026):** "tire essa sombra da legenda, fica estranho".

## O que mudou

- **Saiu a sombra:** a sombra preta desfocada atrás das letras (10 px de desfoque, 4 px para baixo, 75%) foi retirada de todos os textos: gancho, lugares, valores e CTA.
- **Ficou o contorno preto** das letras (7 px no gancho, 6 px no valor, 5 px no nome e na CTA, 4 px nas linhas SemiBold). Sem ele o texto branco some no céu e nas fachadas claras. Se o Diego quiser tirar o contorno também, é só pedir: a mudança é de uma linha.
- **Nada mais mudou:** imagem, cortes, tempos, textos, fonte, tamanhos, posições e cor são os da REV1. A REV2 lê a mesma imagem sem texto da REV1 (`_tmp/rev1/reel_florenca-gratis_rev1_sem_texto.mp4`); `tempos.json` da REV1 continua valendo.

**Regra:** o padrão de edição (CLAUDE.md, 12) diz que a sombra nas letras fica e explica que isso é o contorno escuro. A REV2 segue isso: tira a sombra desfocada e mantém o contorno. A mudança vale para este Reel; se o Diego quiser como padrão de todos os textos gravados, falta registrar.

## Conferência técnica

HEVC Main 10, `hvc1`, 1080 × 1920, yuv420p10le, BT.2020 / HLG, 30/1 qps, 1020 quadros, 34,000 s, áudio AAC mudo (ffprobe). A folha `qa_frames/cortes.jpg` (SDR) mostra um quadro de cada texto: todos legíveis só com o contorno, inclusive sobre o céu claro do Campanário e da CTA.

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_florenca-gratis_rev2.mp4` | 34,00 s, 1080 × 1920, 30 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa muda, texto sem sombra (fora do git: cota de LFS esgotada) |
| `reel_florenca-gratis_rev2_previa.mp4` | Prévia leve (540 × 960, HLG; fora do git) |
| `textos.json` | Cada texto: tempo, linhas, tamanho e caixa em px (iguais à REV1) |
| `qa_frames/cortes.jpg` | Um quadro de cada texto (SDR) |
| `qa_frames/texto_*.png` | Camadas de texto em PNG transparente 1080 × 1920 |

Script: `../scripts/texto_rev2.py`, rodando de dentro de `reels/florenca-gratis/`.
