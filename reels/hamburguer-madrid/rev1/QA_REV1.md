# QA · REV1 · Reel do hambúrguer (Hundred Burgers, Madrid)

**Formato:** Narrado (Trello, formato 04). Voz do Diego gravada no quarto (06/12/2026) sobre imagens da visita (20/03/2026).
**Gancho:** "Provei o melhor hambúrguer do mundo em Madrid e esse é o meu veredito", em letras garrafais, linha a linha, com VEREDITO. em âmbar, sobre o Singular (IMG_3977; pedido do Diego, 07/12/2026).
**Duas versões** (pedido do Diego, 07/12/2026):

| Versão | Arquivo | O que muda |
|---|---|---|
| A | `reel_hamburguer-madrid_rev1_A.mp4` (+ `_previa`, capa, `qa_frames_A/`) | Tudo recortado em 9:16 do vídeo horizontal |
| B | `reel_hamburguer-madrid_rev1_B.mp4` (+ `_previa`, capa, `qa_frames_B/`) | Os 8 planos só de comida entram inteiros, na horizontal "em pé" (girados 90° no sentido horário: quem vira o celular para a esquerda vê a imagem certa); o resto igual à A |

Nas duas: 47,43 s · 1080 × 1920 · 30 qps · −14,0 LUFS · pico −1,4 dBTP · voz e efeitos, sem música (o Diego põe a música no app).

## 1. Voz

- **Eco do quarto:** desreverberação WPE + redução de ruído a 50% (`scripts/limpar_voz.py 30 2 0.5`). A cauda do eco ficou 20,9 dB abaixo da voz (antes 17,8 dB) e o piso caiu de −57,5 para −62,1 dBFS. Uma limpeza mais forte começava a mexer no timbre e ficou de fora para não robotizar. **Validação auditiva pendente (Diego):** o Claude não escuta áudio.
- **Decupagem:** 60,98 s de gravação viraram 45,83 s de voz. Todo silêncio entre os takes e dentro deles foi cortado (35 ms antes e 45 ms depois da palavra; respiros de no máximo 60 ms), com cruzamento de 8 ms. A voz nunca foi acelerada.

**Conferir no ouvido** (transcrição automática):

| Fala | Ouvi como | Na legenda |
|---|---|---|
| f02 | "The 100" | "The Hundred" |
| f03 | "chegam com o horário marcado" (o alinhador leu "tinham um") | "chegam com o horário marcado" |
| f03 | "7h40" e "9h" | "19:40" e "21h" (pedido do Diego, 07/12/2026) |
| f05 | "cargo chefe" | "carro-chefe" |
| f10 | "restamos" | "gastamos" |

## 2. Imagem

- **Cortes na palavra:** 21 de 22 cortes caem no quadro da cena (±0,05 s). O único fora é Madrid → Salvador, onde entra o chicote (troca de lugar) com o `PDX_swish`.
- **Sem tratamento de cor:** só a conversão técnica HLG → SDR (Reinhard, npl 203), o recorte, a estabilização e a aproximação lenta (CLAUDE.md, 12).
- **Estabilização:** o tremor que sobra é 0 px na maioria dos planos. Duas exceções:
  - Na B, o plano "em pé" do Singular chegando (IMG_3975, "eu pedi o Singular") ainda balança ≈ 21 px da fonte (≈ 11 px na tela), já com margem de 1,08.
  - Na B, o close da carne ("60 dias") ficou com 3,9 px.
- **Planos trocados no QA:**
  - "nós chegamos às 7h40 sem reserva": o trecho da selfie da Marina sozinha tremia 224 px. Entrou outro trecho do mesmo vídeo (IMG_3959, 12,0 s), com os dois de guarda-chuva e tremor de 46 px, todo compensado.
  - "A hamburgueria": a câmera passa da porta para o salão (IMG_3958, 1,2 s).
  - "As pessoas chegam com o horário marcado": o lado das mesas do salão lotado, sem dois desconhecidos em destaque.
  - "Na minha opinião": rosto do Diego centralizado.
  - "o hambúrguer é muito bom": o Diego mordendo.
- **Gancho e Singular:** o gancho abre com o Singular (IMG_3977), a pedido do Diego. Para a imagem não se repetir, "eu pedi o Singular" usa o Singular chegando à mesa (IMG_3975, 0,3 s). A notícia passou a ter ao fundo a Marina na mesa com o hambúrguer na mão (IMG_3982).
- **CTA:** "Agora me diz aí" mostra o Diego olhando para a câmera (IMG_3985). Quando a placa do DS entra ("se você já provou..."), o fundo vira a praça em frente ao restaurante à noite, na chuva (IMG_3961, 19h42). Em todos os planos com rosto, a placa, na posição fixa (y ≈ 590–772), cobria os olhos; na praça ela fica sobre os prédios. A posição da placa não mudou.
- **Batata:** o acervo tem só 7,6 s da batata (IMG_3972 e IMG_3973). Ela aparece 4 vezes, sempre em trechos ou enquadramentos diferentes.
- **Fachada:** não existe no acervo. "que fica em Madrid" usa a praça em frente, na chuva. "em Salvador" usa uma foto da internet: Farol da Barra, Fotos Gov/Ba, CC BY 2.0, Wikimedia Commons. O crédito vai na legenda do post. A foto tem 949 px de altura e foi ampliada para 1920, então fica um pouco mais macia que o vídeo.
- **Versão B:** a legenda, os nomes e os números ficam na vertical, mesmo sobre o plano girado. Assim quem não vira o celular continua lendo, e a legenda não muda de lugar no meio do vídeo.

## 3. Texto na tela

- **Legenda:** grupos de 1 a 4 palavras. Cada palavra fica âmbar quando é dita. O maior grupo tem 772 px, dentro do limite de 800 px. Sem degradê e sem caixa: só a sombra nas letras.
- **Nomes e números** (só o que está na fala) entram na palavra e ficam brancos: 19:40, 21H, SINGULAR, JOHNNY DRAMA, 60 DIAS / DRY AGED, PEDIDO OBRIGATÓRIO. Em âmbar eles sumiam sobre o pão e a batata. O âmbar fica no gancho e na legenda.
- **Notícia** (pedido do Diego): um cartão com o título real entre aspas, o veículo e a data (Madrid Secreto, 30/04/2026). O cartão não imita o site. O trecho "elegida la mejor del mundo por tercer año consecutivo" é marcado em âmbar quando o Diego diz "3 anos".
  - O ranking é o The World's Best Burgers: 1º lugar em 2024, 2025 e 2026.
  - **Atenção:** o 3º título saiu em 29–30/04/2026, depois da visita. A fala está certa hoje.
  - O ranking elege a hamburgueria, e a imprensa chama de "la mejor hamburguesa".
- **Conta** (pedido do Diego, euro e real): € 36,50 conta até o valor na palavra, e "≈ R$ 221,64" entra 0,45 s depois.
  - O real é o câmbio de referência do BCE de 20/03/2026 (€ 1 = R$ 6,0724), sem IOF. Não é o valor cobrado no cartão.
  - A nota do câmbio vai na legenda do post.
  - Os itens (batata, 2 hambúrgueres, 2 cocas) entram quando são ditos.
  - O "≈" é desenhado, porque a Anton não tem esse glifo.

## 4. Som

| Momento | Som | Volume |
|---|---|---|
| Fim do gancho (pico no corte, 2,58 s) | `keen` | −6 dB da voz |
| A notícia entra | `PDX_obturador` | −8 dB |
| Chicote Madrid → Salvador | `PDX_swish` | −6 dB |
| A conta em tela cheia | `PDX_impacto` | −4 dB |
| Placa do CTA | `clack` (DS) | −6 dB |

Os volumes são os de trabalho (REFERENCIA_EDICAO_FORMATOS, 4.1). A calibração depende da escuta do Diego.

## 5. DS V2

Só no CTA: a placa "COMENTA AQUI / @PRIMEIRODIAEM" com o módulo de seta, a Chegada e o clack (CLAUDE.md, 6). Do gancho até antes do CTA, valem as fontes e cores do formato (Anton, Inter 800, âmbar #E0AE5C), que não são do DS.

## 6. Pendências para o Diego

1. Ouvir a voz limpa (eco, timbre) e os pontos da tabela da seção 1.
2. Escolher A ou B.
3. Conferir a legenda do post (`../legenda_post.md`).
