# QA · Reel "Ir pra Amsterdam é muito caro" · REV6 (14/12/2026)

**Veredito: pronto. Falta só pôr a música no Edits.** Continua em aberto o valor da Fabel Friet (6,95 euros: uma porção ou as duas?).

**Pedido do Diego (14/12/2026):** ele montou a REV5 no Edits, com música e o gancho "AH, MAS AMSTERDAM É MUITO CARA...", e mandou o padrão de texto:

> Fonte de todos os textos: Montserrat, ou a fonte sans-serif pesada que já está no design system dos vídeos de Barcelona e Roma, se for outra. Não misture famílias.
> - Gancho: ExtraBold, caixa alta, 76–88 px em 1080×1920, entrelinha apertada, branco com contorno/sombra preta forte. Linha secundária em SemiBold, ~44 px.
> - Nome de cada lugar: ExtraBold, 58–64 px. "0 euros": ExtraBold, ~72 px, na cor de destaque do design system.
> - CTA: "Salva pra sua viagem" e "Segue @primeirodiaem" em ExtraBold, 60–64 px. Última linha em SemiBold, ~40 px.

A REV6 é a REV5 com o texto gravado na imagem. Cortes, tempos e cor não mudaram.

## Padrão aplicado

| Elemento | Fonte | Tamanho | Cor | Posição |
|---|---|---|---|---|
| Gancho (0–3 s) | Montserrat ExtraBold, caixa alta, entrelinha 0,98 | 84 px | Branco | Topo do bloco em y 520 (abaixo do rosto do Diego) |
| Linha secundária do gancho | Montserrat SemiBold | 44 px | Branco | Logo abaixo do gancho |
| Nome do lugar | Montserrat ExtraBold | 62 px | Branco | Bloco com a base em y 1390 |
| Valor ("0 euros", "6,95 euros", "3,50 euros") | Montserrat ExtraBold | 72 px | Amarelo Chegada `#FFC21A` (tokens V2, `color.signal.500`) | Abaixo do nome |
| CTA, linhas 1 e 2 (36–39 s) | Montserrat ExtraBold | 62 px | Branco | Bloco com a base em y 1390 |
| CTA, última linha | Montserrat SemiBold | 40 px | Branco | Abaixo |

- **Contorno e sombra:** contorno preto de 7 px no gancho, 6 px no valor, 5 px no nome e na CTA e 4 px nas linhas SemiBold. Sombra preta desfocada (10 px, deslocada 4 px para baixo, 75%). Não há caixa nem fundo atrás do texto (CLAUDE.md, 12).
- **Posição:** tudo centrado em x 540, com linhas de até 808 px. Todas as linhas ficam dentro da zona segura x 72–944 e y 256–1440 (o script confere e para se alguma sair); medidas em `textos.json`.
- **Tempo:** cada texto entra e sai no corte da própria imagem. Não há texto de 33 a 36 s, e a CTA vai de 36 a 39 s.
- **Fonte:** Barcelona e Roma não têm texto gravado (o texto ia no Edits), então não havia outra fonte "já em uso". Foi usada a Montserrat variável do Google Fonts (licença OFL), salva em `../fontes_texto/` com a licença.
- **Branco no HDR:** o vídeo continua em HLG. O texto foi convertido para HLG pela ITU-R BT.2408, com o branco gráfico em 75% do sinal (Y medido 729 contra o alvo de 721). Assim o branco não estoura na tela do celular.

## O que eu decidi (dá para trocar)

| Item | Texto | Por quê |
|---|---|---|
| Linha secundária do gancho | "Olha quanto custa ver isso:" | Arma a virada do "0 euros" que vem logo depois |
| Última linha da CTA | "Toda cidade tem um primeiro dia." | É a tagline da marca (DS V2, Plataforma) e fecha com o ativo verbal |
| Quebras | "AH, MAS / AMSTERDAM / É MUITO CARA...", "Stroopwafel no / Albert Cuyp", "Heineken Experience / (por fora)" | "AH, MAS AMSTERDAM" não cabe em 808 px a 84 px; as quebras seguem o sentido da frase |
| Gancho só de 0 a 3 s | No rascunho do Edits ele ia até ~5,5 s | A partir de 3 s entra o "Canais de Amsterdam / 0 euros". Dois textos juntos na tela brigariam |

## Divergências registradas (exceção deste Reel)

1. **Amarelo no meio do Reel.** A regra geral é DS só no CTA (CLAUDE.md, 6). O amarelo do DS nos valores foi pedido pelo Diego **para este Reel**. Não vira regra global.
2. **Tipografia da CTA.** O DS V2 tem tipografia própria (Barlow e Barlow Condensed, que não estão no repositório, Pendência 1). Aqui a CTA segue o pedido do Diego: uma família só, Montserrat. Também é exceção deste Reel.

## Som

Faixa muda, como nas revisões anteriores. A música do rascunho do Edits não foi copiada: no padrão do perfil, a música entra no app (CLAUDE.md, 12).

## Entrega

| Arquivo | Conteúdo |
|---|---|
| `reel_amsterdam-gratis_rev6.mp4` | 39,00 s, 1080 × 1920, 24 qps, HEVC Main 10, HLG, BT.2020, `hvc1`, faixa de áudio muda, texto gravado |
| `reel_amsterdam-gratis_rev6_previa.mp4` | Prévia leve (540 × 960, HLG) |
| `textos.json` | Cada texto: tempo, linhas, tamanho e caixa em px |
| `qa_frames/cortes.jpg` | Um quadro de cada texto (visto em SDR) |
| `qa_frames/texto_*.png` | As camadas de texto em PNG transparente 1080 × 1920, caso o Diego queira reaproveitar |

Script: `../scripts/texto_rev6.py`, que roda de dentro de `reels/amsterdam-gratis/` e lê a REV5. Os vídeos não foram para o git porque a cota de Git LFS do repositório acabou.
