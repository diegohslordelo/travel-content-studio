# QA · REV2 · Reel do hambúrguer (Hundred Burgers, Madrid)

**Parte da REV1** (`../rev1/QA_REV1.md`, versões A e B): voz, texto na tela, notícia, conta, sons e DS continuam como lá, exceto o que está abaixo.

**Entrega:** uma versão só, mesclada (pedido do Diego, 07/12/2026), em `reel_hamburguer-madrid_rev2.mp4` (+ `_previa`, capa, `qa_frames/`). Medições finais: `_tmp/conferir_M.json`.

## O que mudou em relação à REV1

### 1. Voz: 2 takes regravados

O Diego regravou dois takes em 07/12/2026, com a mesma frase. Os arquivos estão no Drive, na pasta Youtube/Madrid/Hundred, e foram baixados como `fonte/voz/voz12.wav` e `voz13.wav`. Os originais não foram alterados.

| Fala | Take antigo | Take novo | Texto |
|---|---|---|---|
| f01 (gancho) | voz01 | voz12 ("Praça Ernesto Lebram.m4a") | Igual: "Provei o melhor hambúrguer do mundo em Madrid e esse é o meu veredito." |
| f05 | voz05 | voz13 ("Praça Ernesto Lebram 2.m4a") | Mudou um pouco: "eu pedi o Singular, **que foi** eleito o melhor do mundo, e Marina pediu **o** Johnny Drama". A legenda acompanha |

- **Processamento:** a mesma limpeza (WPE 30/2 + redução de ruído a 50%), o mesmo alinhamento e a mesma decupagem.
- **Duração:** a voz decupada tem 46,56 s, e o Reel ficou com 48,16 s.
- **Escuta:** o Whisper ouviu "carro-chefe" no take novo; antes ouvia "cargo chefe". A validação auditiva continua sendo do Diego.

### 2. Formato das imagens (versão mesclada)

| Plano | Formato |
|---|---|
| Singular (gancho, "eu pedi o Singular", carne, "a expectativa pesa") | Vertical, recortado do vídeo horizontal |
| Johnny Drama | Inteiro, na horizontal "em pé", sem recorte. O recorte vertical já usa o quadro inteiro na altura e não dá para afastar mais (Diego: "se você não conseguir deixar elas mais afastadas, deixe na horizontal em pé") |
| Batata (as 4 cenas) | Inteira, na horizontal "em pé", sem recorte |
| Resto (salão, praça, Diego, Marina) | Vertical, recortado do vídeo horizontal |

"Em pé" é o mesmo giro da versão B: 90° no sentido horário. A legenda e os nomes continuam na vertical.

### 3. Pessoas

O Diego pediu uma imagem dele comendo, escolhida melhor que na REV1. Na REV1 havia rostos demais; na montagem seguinte, nenhum.

- **"E de fato o hambúrguer é muito bom":** o Diego mordendo (IMG_3985, 2,3 s), quase com o quadro inteiro na altura e sem aproximação. A margem de 1,08 serve só para estabilizar: com o quadro inteiro sobravam 35 px de tremor, e agora não sobra nada.
- **"a gente esperava mais":** a Marina provando, sem aproximação (como antes).
- **Fora isso:** nenhum rosto em close.

### 4. Fundo das animações

O Diego pediu "uma foto da hamburgueria como imagem de fundo, com opacidade" na notícia, no horário e na conta.

- **Pesquisa:** não existe foto livre da Hundred. A Wikipedia da rede não tem imagem, e as fotos de imprensa são © Hundred Burgers.
- **Solução:** entrou o salão da Hundred gravado por eles: um quadro do IMG_3958 aos 4,9 s, no lado das mesas e das luminárias, com 35% de opacidade sobre o fundo escuro do formato. Não há crédito a dar, porque a imagem é do acervo.
- **Exceção registrada:** é a única imagem com opacidade (escurecida) no Reel, por pedido do Diego, e só nas animações. A regra "imagens sem tratamento" (CLAUDE.md, 12) continua valendo para as cenas.

### 5. Estabilização

- A chegada na praça (961C4420, vídeo vertical) ganhou margem de 1,14. O tremor que sobra caiu de 40 px para 11 px da fonte.
- O tremor que sobra é 0 px nos outros planos, exceto o close da carne (14 px) e a Marina (7 px).

## 6. Som

Igual à última montagem da REV1: sem `keen` (pedido do Diego); `PDX_obturador` na notícia, `PDX_swish` no chicote para Salvador, `PDX_impacto` quando o valor para em € 36,50 e o `clack` do DS na placa do CTA.

## Pendências para o Diego

1. Ouvir os dois takes novos e a voz inteira.
2. Conferir se o Johnny Drama e a batata "em pé" ficaram como você imaginou.
