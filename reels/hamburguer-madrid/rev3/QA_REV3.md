# QA · REV3 · Reel do hambúrguer (Hundred Burgers, Madrid)

**Parte da REV2** (`../rev2/QA_REV2.md`): versão mesclada, takes regravados, imagens, fundo das animações, texto na tela e sons iguais. Muda só a decupagem da voz.

**Entrega:** `reel_hamburguer-madrid_rev3.mp4` (+ `_previa`, capa, `qa_frames/`). Medições: `_tmp/conferir_M.json`.

## Decupagem: só entre as gravações

**Pedido do Diego (07/12/2026):** "Cada gravação não precisa ser decupada dentro da gravação, só o começo e final da frase... O que precisa ser decupado é entre as gravações."

- **Antes (REV1 e REV2):** pausas maiores que 90 ms dentro de um take eram cortadas, e uma passada final reduzia todo respiro a 60 ms. Na REV2 saíram 2 pausas e 7 respiros (0,32 s no total).
- **Agora:** cada gravação entra inteira, com as pausas e os respiros como foram gravados, e são 11 trechos, um por gravação.
  - **Corte no começo e no fim:** só o silêncio antes da 1ª palavra (fica uma folga de 35 ms) e depois da última. No fim, a voz vai até a energia cair 30 dB, por no máximo 150 ms, para não comer o fim da palavra.
  - **Junção:** cada gravação entra logo depois da anterior, com cruzamento de 8 ms.
  - **Duração:** a voz tem 47,47 s (antes 46,56 s) e o Reel, 49,07 s.
- **Script:** `scripts/decupar.py`. O corte dentro do take e a passada de respiros foram retirados.

As cenas continuam ancoradas nas palavras, então todos os cortes de imagem acompanharam o novo tempo da voz.

## Pendência

Ouvir as junções entre as gravações e a voz inteira. Eu não escuto áudio; essa validação é sua.
