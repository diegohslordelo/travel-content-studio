# QA · Quanto custa Barcelona · REV3 (04/12/2026)

**Veredito: pronto para o Diego conferir as imagens, nas duas versões pedidas (completa e com cortes).** Mudam só as imagens: voz, cortes, legendas, placar, mapas, efeitos e CTA são os da REV2. Onze planos trocados ou reenquadrados por planos mais abertos e estáveis, tirados dos clipes brutos do Drive pelas folhas de contato.

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_barcelona-custo_rev3_original_com-placar.mp4` | **Versão completa** (a "original" da REV2) · 79,40 s, −14,0 LUFS, pico −1,4 dBTP, 89,9 MB |
| `reel_barcelona-custo_rev3_cortes_com-placar.mp4` | **Versão com cortes** · **62,57 s**, −14,0 LUFS, pico −1,4 dBTP, 90,4 MB |
| `*_previa.mp4` | Prévias leves (540 × 960) das duas |
| `capa_barcelona-custo_rev3.jpg` | Capa: o gancho completo sobre a fachada inteira da Casa Batlló |
| `qa_frames/cenas_<versão>_com-placar.jpg` · `qa_frames/um_por_segundo_<versão>_com-placar.jpg` | Um quadro por cena · um por segundo, de cada versão |

Formato: 1080 × 1920, 30 qps, H.264 + AAC 48 kHz. Os `.mp4` entram no git sem LFS (`rev3/.gitattributes`), como na REV1 e na REV2. A acelerada não foi refeita (o Diego pediu só a completa e a com cortes); sai do mesmo pipeline com `VARIANTE=acelerada`, se ele pedir.

## Pedido do Diego × como ficou

| Pedido (04/12/2026) | Como ficou |
|---|---|
| "Mude o take da comida" · "não gostei daquele take da tapa. Tá meio trêmulo" · "mude o take do Mercadona" | As quatro cenas de comida trocadas por planos abertos, com a mesa, as pessoas e o salão: bravas, tapas do Momo (o tremido), pa amb tomàquet e Mercadona. Mais a barraca de churros, na completa |
| "Tem um monte de take aí que tá muito perto dos pontos turísticos… refaça esses takes pegando um ângulo mais amplo" · "escolher os vídeos que mostrem bem as coisas" | Casa Batlló, Camp Nou (duas cenas), Parque Güell (banco), Casa Vicens e ônibus trocados ou reenquadrados. Onde havia clipe vertical do lugar inteiro, entrou o vertical (Batlló, rua de Gràcia); nos horizontais, o recorte 9:16 foi posto no que identifica o lugar |
| "Não precisa revisar o vlog… você tem as folhas de contato dos vídeos na pasta, olhe lá" | Escolha feita pelas 47 folhas de contato de `Youtube/analise/Barcelona` (Drive). Baixados só os 13 clipes candidatos para `fonte/clipes/`; entraram 7 (os outros 6 estão abaixo, com o motivo). O dia 11/03 (Sagrada Família, Parque Güell, Tapa Tapa, churros) não tem clipe bruto no índice do Drive: esses saem do vlog, como antes, mas em planos mais abertos |
| "Me mande só a versão com cortes e a versão completa", "já com o link pra baixar" | As duas, com placar, e os links no fim da resposta |

## Planos trocados (antes → depois)

Tempos da versão com cortes; na completa, as mesmas cenas, nos tempos da REV2.

| Cena (fala) | Tempo | Antes (REV2) | Agora (REV3) | Por quê | Tremor restante |
|---|---|---|---|---|---|
| Gancho, "e conhecer os principais pontos turísticos?" | 2,43–4,77 | Balcões da Casa Batlló, recorte de um horizontal | **Fachada inteira da Casa Batlló, plano vertical** (IMG_1093, 10/03, 18:40) | Mostra o prédio inteiro no gancho, da torre às portas | 4,1 px (plano inteiro, sem margem; ≈ 2 px na tela) |
| "o Camp Nou. Tudo isso sem deixar de" | 14,03–16,00 | Bolas de Ouro (detalhe de vitrine) | **O estádio por fora, em obras, com o ônibus do Barça** (IMG_0503) | Diz "Camp Nou" sem precisar de legenda | 0 (de 42 px) |
| "comer o melhor da culinária catalã." | 16,00–17,87 | Close do pa amb tomàquet | **O salão do Tapa Tapa: placas do bar, luminárias e balcão** (vlog 32:48) | O restaurante aberto, no lugar do prato em close | 0 (de 70 px; a panorâmica fica) |
| "que é um bairro mais residencial, e ficou 426 euros…" | 25,73–29,10 | Close da fachada da Casa Vicens | **Rua residencial de Gràcia, plano vertical** (IMG_0865, logo depois da Casa Vicens) | É o que a fala descreve; a Casa Vicens continua na cena anterior (esquina aberta) | 0 (de 32 px; o andar fica) |
| "De transporte na cidade, nós compramos o passe" | 29,10–31,23 | Marina de costas, o ônibus cortado na borda | **O mesmo plano, recortado no ônibus da TMB** (foco 0,16) | O ônibus aparece inteiro | 0 (de 28 px) |
| "De ingresso compramos Camp Nou 31 euros," | 39,53–41,67 | Diego de costas na sala de troféus | **A vitrine de troféus do museu, com as camisas do Barça** (IMG_0518) | Mostra o que o ingresso de 31 € dá: o museu | 0 (de 86 px) |
| "Parque Güell 18. De alimentação" | 43,20–45,13 | Close do mosaico do banco | **O banco de trencadís visto de baixo, sobre as colunas** (vlog 31:00) | O banco inteiro com a Sala Hipostila | 0 (de 16 px) |
| "a gente gastou aproximadamente 91 euros por pessoa," | 45,13–47,47 | Close das patatas bravas | **A mesa do primeiro jantar: a Marina, as bravas, a cerveja e o salão** (IMG_0816-1) | Mesa aberta; trecho com o celular parado | 0 (de 12 px) |
| "isso dá mais ou menos 30 euros por dia." | 47,47–49,77 | Prato de tapas do Momo, tremido | **A Marina com a paella na mesa do Momo, o salão atrás** (IMG_0999) | Celular apoiado na mesa: estável | 0 (de 13 px) |
| "Para economizar aqui, a gente fez mercado para tomar café da manhã no hotel." | 49,77–52,93 | Fachada do Mercadona, tremida, com as cabeças dos dois embaixo | **A Marina pegando os croissants na padaria do Mercadona, com o corredor e os carrinhos** (IMG_0798) | Mostra a compra do café da manhã, que é a fala | 0 (de 31 px) |
| "Durante o dia era comida de rua…" (só na completa) | 59,13–61,53 da completa | Close da vitrine de churros | **A barraca da Xurreria Trébol, com o vendedor e os churros no balcão** (vlog 28:10) | Comida de rua com a barraca, no lugar do close | 2,7 px (de 16 px) |

Tremor: deslocamento médio (RMS) que a estabilização não conseguiu tirar, em pixels da fonte (`_tmp/<versão>/broll.json`). Antes da estabilização, os planos novos medem de 4 a 86 px (o maior é a vitrine do museu, filmada andando); com a margem do recorte, ficam em 0 px, exceto a Batlló (4,1 px, porque o plano vertical entra inteiro, sem margem) e os churros (2,7 px).

**Ficaram como estavam** (já abertos ou de pessoa, não de detalhe): Sagrada Família do gancho, Plaça de Catalunya, La Pedrera, teto da Sagrada Família, dragão do Parque Güell, esquina da Casa Vicens, saída do metrô, mapas, torres da Sagrada Família, praia, CTA e, na completa, Montjuïc, a Marina andando, a pizza, os vitrais e o Arc de Triomf.

**Candidatos vistos e descartados:** IMG_1086 (Batlló vertical, mais tremido que o IMG_1093), IMG_0864-1 (Casa Vicens vertical, mas só detalhe da fachada), IMG_0992 (tapas do Momo: no 9:16 fica um close da Marina), IMG_0819 (outro jantar: a Marina no celular, sem a comida), IMG_0822 (salão do jantar, sem a mesa), IMG_0801 (fachada do Mercadona, tremida). O trecho com as bravas e o Diego erguendo a cerveja (IMG_0816-1, 22–25 s) só para a câmera em 24,3 s: não dá 2,3 s estáveis.

## Decisões e exceções desta revisão

1. **Clipes brutos como fonte:** até a REV2, toda imagem saía do master do vlog. Agora a cena pode vir do clipe original do iPhone (`video.fonte` = `IMG_xxxx` em `cenas.json`, lido de `fonte/clipes/`, fora do git), com a mesma conversão técnica HLG → SDR e sem tratamento de cor (CLAUDE.md, 12). Nos verticais (Batlló, rua de Gràcia) o quadro é o do celular inteiro; a Batlló fica sem aproximação (tremor de 4 px) e a rua com 1,06 para a estabilização.
2. **Contexto verdadeiro:** cada plano novo é do momento que a fala cita (o primeiro jantar, o almoço do Momo, a compra do café da manhã no Mercadona em 09/03, o museu do Camp Nou). A paella do Momo é o almoço do 2º dia, o mesmo restaurante da cena antiga.
3. **Cache dos recortes:** a troca mostrou que um recorte refeito era gravado por cima do arquivo compartilhado (link físico) com as outras variantes e a REV1. Corrigido em `scripts/reel.py` (apaga antes de gravar) e os recortes velhos dessas 11 cenas foram descartados do cache. Os vídeos da REV1 e da REV2 no git não mudam.
4. **As decisões da REV1 e da REV2 continuam valendo** (placar como exceção pedida pelo Diego, sem `keen`, cortes da versão com cortes): `../rev2/QA_REV2.md`, "Decisões e exceções".

## Medido no vídeo final (`scripts/reel.py conferir`)

| Ponto | Completa | Com cortes |
|---|---|---|
| Duração | 79,40 s | 62,57 s |
| Loudness | −14,0 LUFS · pico −1,4 dBTP | −14,0 LUFS · pico −1,4 dBTP |
| Cenas | 28 · de 1,53 a 5,57 s, média 2,84 s | 22 · de 1,53 a 5,57 s, média 2,84 s |
| Cortes no quadro da cena (±0,05 s) | 26 de 27; o que falta (La Pedrera → teto da Sagrada) existe, mas o detector não o pega, como na REV1 e na REV2 | 20 de 21 (o mesmo) |
| Legendas | 88 grupos, a maior 798 px (limite 800) | 65 grupos, 798 px |
| Tamanho | 89,9 MB · prévia 13,8 MB | 90,4 MB · prévia 10,7 MB |

Folhas de cena (`qa_frames/cenas_*`) conferidas no olho: os 11 planos novos aparecem no recorte esperado, sem borda preta, e a legenda e as etiquetas do placar continuam legíveis sobre eles.

## Conferir no olho e no ouvido

1. **Os 11 planos novos** (tabela acima): se cada um mostra bem o lugar ou a comida. É o ponto desta revisão.
2. **Áudio:** o mesmo da REV2 (voz, efeitos, mixagem); a lista de escuta de lá continua valendo (`../rev2/QA_REV2.md`, "Conferir no ouvido", itens 2 a 5).

## Pendências

1. As da REV2 (`../rev2/QA_REV2.md`, "Pendências"): cafés, cotação, versão sem placar se pedida, regra do `keen` e exceção do placar.
