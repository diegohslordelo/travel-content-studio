# QA · Quanto custa Barcelona · REV4 (04/12/2026)

**Veredito: pronto para o Diego ouvir, nas duas versões (completa e com cortes).** Muda só a voz: o espaço entre as falas e a respiração no meio da frase saíram, sem cortar palavra e sem acelerar a voz. Imagens, legendas, placar, mapas, efeitos e CTA são os da REV3 e acompanham a voz nova sozinhos (cada cena e cada legenda está presa a uma palavra).

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_barcelona-custo_rev4_original_com-placar.mp4` | **Versão completa** · **78,00 s** (REV3: 79,40 s) · −14,0 LUFS, pico −1,4 dBTP, 90,0 MB |
| `reel_barcelona-custo_rev4_cortes_com-placar.mp4` | **Versão com cortes** · **61,40 s** (REV3: 62,57 s) · −14,0 LUFS, pico −1,4 dBTP, 90,4 MB |
| `*_previa.mp4` | Prévias leves (540 × 960) das duas |
| `capa_barcelona-custo_rev4.jpg` | Capa (a mesma imagem da REV3: o gancho completo sobre a Casa Batlló) |
| `qa_frames/voz_cortes_<versão>.jpg` | **Novo:** espectrograma de cada ponta de cada pedaço da voz, com o corte novo, o corte de antes, as palavras e a energia |
| `qa_frames/cenas_<versão>_com-placar.jpg` · `qa_frames/um_por_segundo_<versão>_com-placar.jpg` | Um quadro por cena · um por segundo |

Formato: 1080 × 1920, 30 qps, H.264 + AAC 48 kHz. Os `.mp4` entram no git sem LFS (`rev4/.gitattributes`), como nas revisões anteriores.

## Pedido do Diego × como ficou

| Pedido (04/12/2026) | Como ficou |
|---|---|
| "Diminuir alguns milissegundos entre falas minhas" | O tom do quarto entre o fim de uma fala e o começo da outra caiu de **145 ms em média (50 a 217 ms) para 62 ms (23 a 113 ms)** na completa, e de **138 ms (50 a 217 ms) para 55 ms (23 a 65 ms)** na com cortes |
| "Como se não estivesse nem respirando falando" | A única pausa de respiração no meio de frase com mais de 0,15 s de silêncio, em "lugares mais famosos, \| mas a gente visitou", caiu de ≈ 190 ms para 65 ms. As outras lacunas entre palavras têm menos de 0,15 s e já são a fala corrida (fim de sílaba e consoante), não respiração |
| "Sem cortar nenhuma palavra minha" | O corte é feito pela energia da voz, sempre no silêncio: depois do último som da fala e antes do primeiro. O corte novo nunca vai além do corte da REV3, que é o que o Diego já ouviu. As 281 palavras da completa e as 207 da com cortes continuam todas lá (mesmo texto alinhado) |
| Sem acelerar | A voz não foi acelerada: só sai silêncio. Velocidade 1,0 nas duas |

**Quanto encurtou:** voz da completa de 77,80 s para 76,39 s (−1,41 s); da com cortes, de 60,97 s para 59,80 s (−1,17 s). O vídeo final perde o mesmo: 1,40 s e 1,17 s.

## Como foi feito (`scripts/aperto.py`, parâmetros em `edicao.json` → `audio.aperto`)

1. **Energia da voz**, em janelas de 10 ms a cada 5 ms, no mesmo áudio filtrado que entra no vídeo. O piso é o tom do quarto de cada gravação (percentil 5); silêncio é tudo até 12 dB acima dele.
2. **Fim de cada fala:** o primeiro silêncio de pelo menos 0,10 s depois da última palavra; o corte fica 40 ms dentro dele. **Começo:** o último silêncio de 0,10 s antes da primeira palavra; o corte fica 30 ms antes do fim dele. Os 30 ms de fade-out e os 10 ms de fade-in das pontas (os da REV1) cabem nessas margens: a fala nunca é atenuada.
3. **Respiração no meio da frase:** silêncio de pelo menos 0,15 s entre duas palavras (nunca no miolo de uma palavra), cortado com as mesmas margens.
4. **Só aperta:** se o silêncio não aparece dentro do trecho da REV3, aquela ponta fica como estava. Ficaram como na REV3: o fim de "muita gente erra ao visitar Barcelona?" (já no limite), o fim de "culinária catalã", o fim de "49 euros", o fim de "Parque Güell 18", o começo de "Somando tudo" e o começo de "Você não precisa…" (a gravação começa 65 ms antes da voz).
5. **Sem arredondar para o quadro:** até a REV3, cada trecho tinha um número inteiro de quadros (o fim podia andar até 17 ms). Agora o corte cai no ponto exato da amostra; as cenas continuam no quadro, presas às palavras.

`qa_frames/voz_cortes_original.jpg` mostra as 34 pontas da completa (28 na com cortes): em todas, o corte novo (ciano) está no silêncio, depois da queda da energia da última sílaba e antes da subida da primeira. Com `audio.aperto.ativo = false`, o pipeline refaz a voz da REV3.

## Medido no vídeo final (`scripts/reel.py conferir`)

| Ponto | Completa | Com cortes |
|---|---|---|
| Duração | 78,00 s | 61,40 s |
| Loudness | −14,0 LUFS · pico −1,4 dBTP | −14,0 LUFS · pico −1,4 dBTP |
| Cenas | 28 · de 1,57 a 5,50 s, média 2,79 s | 22 · de 1,53 a 5,50 s, média 2,79 s |
| Cortes no quadro da cena (±0,05 s) | 25 de 27 | 19 de 21 |
| Legendas | 88 grupos, a maior 798 px (limite 800) | 65 grupos, 798 px |
| Tamanho | 90,0 MB · prévia 13,6 MB | 90,4 MB · prévia 10,5 MB |

Os dois cortes que o detector não pega existem: La Pedrera → teto da Sagrada (o mesmo da REV1 à REV3) e, agora também, Sagrada → Casa Batlló no gancho, em 2,37 s, conferido quadro a quadro (a nota de mudança de cena deu 0,245, abaixo do limiar de 0,25 do detector, porque o texto grande do gancho fica igual nos dois planos). Folhas de cena conferidas no olho: os mesmos planos da REV3, sem borda preta, legenda e placar legíveis.

## Conferir no ouvido

O Claude não ouve áudio: tudo acima é medido no sinal. A escuta é do Diego.

1. **O ritmo geral:** se a fala ficou corrida, sem parecer cortada. Se em algum ponto ficou apertado demais, a margem sobe em `edicao.json` (`margem_fim_s` / `margem_inicio_s`) sem mexer no resto.
2. **As junções mais curtas** (completa): "…Parque Güell 18. \| De alimentação…" (23 ms), "…49 euros. \| Na hospedagem…" (37 ms) e "…famosos, \| mas a gente visitou…" (a respiração cortada).
3. **O fim de "Parque Güell 18."**: depois do "18" há uns ruídos curtos (respiração ou boca) que o corte da REV3 já pegava pela metade. Ficaram como estavam; vale ouvir se incomodam.
4. O resto da escuta da REV2 continua valendo (`../rev2/QA_REV2.md`, "Conferir no ouvido", itens 2 a 5).

## Pendências

1. As da REV2 (`../rev2/QA_REV2.md`, "Pendências"): cafés, cotação, versão sem placar se pedida, regra do `keen` e exceção do placar.
2. A acelerada não foi refeita (o Diego pediu só a completa e a com cortes). Sai do mesmo pipeline com `VARIANTE=acelerada`, já com a voz apertada.
