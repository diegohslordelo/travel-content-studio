# QA · Reel "Amsterdam não quer você lá" · REV2

Base: REV1 (`../rev1/QA_REV1.md`). Pedido do Diego: trocar só o take da batata (a foto da REV1 ficou borrada) por um vídeo da Marina comendo, podendo ser em tela cheia.

## Mudança

Cena `batata`, 65,13–66,57 s ("que você não vai se arrepender"): saiu o quadro parado de `IMG_1817-1.MOV`, em tela dividida; entrou vídeo de `IMG_1817.MOV` (original 4K, a partir de 20,1 s), em tela cheia. O original foi gravado de cabeça para baixo e é girado 180° (`"girar": true`). Recorte só na Marina. Sem tratamento de cor (só HLG para SDR).

## Conferência

| Ponto | Resultado |
|---|---|
| Quadros diferentes da REV1 | 43 de 2.338, todos entre 65,13 e 66,53 s |
| Áudio | Idêntico ao da REV1 (mesmo MD5) |
| Duração | 77,93 s |

A cena dura 1,4 s, abaixo dos 2 s usados para o acervo, porque o tempo da fala não mudou. Vídeos fora do git (cota de Git LFS).
