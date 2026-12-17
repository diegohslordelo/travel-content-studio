# QA · REV2 · "Se você só tem um dia na Bélgica" (narrado)

**Entrega:** `rev2/reel_belgica-um-dia_rev2.mp4` (1080 × 1920, 30 qps, 53,0 s, −14,1 LUFS, pico −1,4 dBTP), a prévia leve `rev2/reel_belgica-um-dia_rev2_previa.mp4` e a capa `rev2/capa_belgica-um-dia_rev2.jpg`, que é igual à da REV1. Os .mp4 ficam fora do git porque a cota de Git LFS acabou (ver `rev1/QA_REV1.md`) e foram entregues na conversa.

## O que mudou em relação à REV1

O Diego pediu em 17/12/2026: "A parte da grand place, coloque antes da gravação do manneken pis".

- **Ordem das gravações:** 1, 3, 4, 5, 6, 7, 8, 9, 10, **2**, 11, 12, 13. A gravação 2 ("E aí aproveita a noite… a Grand-Place") agora vem depois de "voltar para a capital no final de tarde" e antes de "E a estátua do menino mais famoso da cidade". Nenhuma palavra foi cortada e a voz não foi acelerada.
- **As imagens vão junto com a fala:** a Grand-Place à noite (IMG_2411, 34,37 s) e a panorâmica até o Hôtel de Ville (IMG_2190, 36,20 s) passaram para o novo lugar, sem mudar o trecho de cada plano.
- **Depois do gancho** vem a gravação 3 ("Eu passei um dia lá…"). O "lá" agora se refere a Bruxelas, a cidade que o gancho acabou de citar. O `keen` continua com o pico no corte do gancho (3,03 s).
- **Marcador "POR FIM":** cobre 28,0–39,1 s, ou seja, a volta para a capital, a noite na Grand-Place e o fim antes do Manneken Pis.
- O resto não mudou: as cenas, os recortes, as legendas, o CTA do DS, os sons e o master. O alinhamento palavra a palavra foi refeito sobre a voz na nova ordem (218 palavras).

## Conferido

- **Cenas:** 23, com a menor de 1,47 s (Chez Albert, de propósito) e a maior de 3,07 s (CTA). Trem da volta e Grand-Place à noite têm 1,83 s cada. A noite não pode ser mais longa porque o plano borra depois de 2,3 s.
- **Cortes:** 21 de 22 caem no quadro da cena. O 22º é o chicote para Bruges.
- **Legendas:** 67 grupos; o maior tem 756 px (limite 800).
- **Folhas de QA:** `rev2/qa_frames/`.
- Os pontos de escuta da REV1 continuam valendo: volume do `keen` e do swish, nível entre os blocos e as emendas. A emenda nova a ouvir é a da fala 10 com a fala 2 (34,4 s).

## Legenda do post

É a mesma da REV1 (`rev1/legenda_post.md`), porque o texto não mudou.
