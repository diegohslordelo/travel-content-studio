# QA · Reel "Ir pra Barcelona é muito caro" · REV1 (01/12/2026)

**Veredito: pronto para o Diego pôr o texto no Edits.** Sem fala, sem música e **sem texto gravado na imagem**: o texto entra no app Edits, com as fontes dele (pedido do Diego, 01/12/2026). As prévias de fonte (`../previa_fontes/` e `../previa_fontes_v2/`) ficam só como registro.

## Entrega

| Arquivo | O que é |
|---|---|
| `reel_barcelona-gratis_rev1.mp4` | Final: 1080 × 1920, 30 qps, H.264 + AAC 48 kHz, **25,00 s** |
| `reel_barcelona-gratis_rev1_previa.mp4` | Prévia leve (540 × 960) |
| `tempos.json` | Início e fim de cada corte e o texto de cada um |
| `qa_frames/` | Um quadro por cena e dois por segundo |

Script: `../scripts/reel.py`, que roda de dentro de `reels/barcelona-gratis/`. Os brutos ficam em `../fonte/`, fora do git.

## Texto para digitar no Edits

Uma cor só (branco), fonte do Edits, centralizado. Cada texto entra no início do corte e sai no fim dele.

```
0,0–2,5 s    Ir pra Barcelona é muito caro
2,5–5,0 s    Vista da Sagrada Família
             0 euros
5,0–7,5 s    Montjuïc
             0 euros
7,5–10,0 s   Barceloneta
             0 euros
10,0–12,5 s  Arco do Triunfo
             0 euros
12,5–15,0 s  Parque da Cidadela
             0 euros
15,0–17,5 s  La Rambla
             0 euros
17,5–20,0 s  Muro do Beijo
             0 euros
20,0–22,5 s  Catedral de Barcelona (por fora)
             0 euros
22,5–25,0 s  Casa Batlló e Casa Milà (por fora)
             0 euros
```

## Cortes

| # | Tempo (s) | Lugar | Fonte | Trecho do bruto |
|---|---|---|---|---|
| 0 | 0,00–2,50 | Gancho: Diego andando de costas até o Arco do Triunfo (terceira pessoa) | IMG_0781 | 4,00–6,50 s, recorte no Diego |
| 1 | 2,50–5,00 | Sagrada Família (de fora, praça com palmeiras) | vlog exportado `copy_71526AEF….mov` (os brutos do 3º dia não estão no Drive) | 1572,80–1575,30 s (plano de 1572,0 a 1576,1) |
| 2 | 5,00–7,50 | Montjuïc: vista do terraço do MNAC (colunas, avenida e cidade) | IMG_0584 | 1,00–3,50 s |
| 3 | 7,50–10,00 | Barceloneta: praia com o Hotel W | IMG_0690 (2) | 15,00–17,50 s |
| 4 | 10,00–12,50 | Arco do Triunfo: palmeiras abrindo para o arco | IMG_0778 (vertical) | 0,05–2,55 s |
| 5 | 12,50–15,00 | Parque da Cidadela: Cascada | IMG_0723 | 4,50–7,00 s |
| 6 | 15,00–17,50 | La Rambla | IMG_1032-1 (vertical) | 0,30–2,80 s |
| 7 | 17,50–20,00 | Muro do Beijo (mosaico) | IMG_0899 (vertical) | 0,00–2,50 s (cabeças entram depois de 2,5 s) |
| 8 | 20,00–22,50 | Catedral de Barcelona, fachada e escadaria | IMG_0912 (vertical) | 0,80–3,30 s |
| 9a | 22,50–23,73 | Casa Batlló | IMG_1086 (vertical) | 0,50–1,73 s |
| 9b | 23,73–25,00 | Casa Milà | IMG_1099 (vertical) | 2,00–3,25 s |

O item 9 junta as duas casas em 2,5 s (1,23 s + 1,27 s), porque é um item só na lista do Diego.

## Tratamento

- **Imagem:** só técnico. Conversão HLG → SDR (Möbius, a mesma da Grand-Place), recorte 9:16 nos planos horizontais e estabilização do recorte (vidstab, suavização 20, zoom fixo de 4%). Sem cor, filtro, grão ou degradê (CLAUDE.md, 12).
- **Som:** só o `keen`, com o pico (0,96 s do arquivo) no corte gancho → Sagrada (2,50 s); ele começa em 1,54 s. O ambiente dos brutos foi tirado (tinha fala). Sem música (pedido do Diego).
- **Volume:** pico de −8,7 dBFS. O vídeo não tem voz, então o "−6 dB da voz" não se aplica; o nível é provisório e precisa ser calibrado na escuta, junto com a música que o Diego puser no app.

## Fatos conferidos

- **Catedral:** a visita turística custa 16 € (2026) e a entrada é gratuita só nas horas de culto ([ThisIsBarcelona](https://thisisbarcelona.com/es/tickets/catedral-barcelona/), [Barcelona Urbana](https://barcelonaurbana.com/blog/catedral-barcelona-precio-entrada-cuando-es-gratis)). Por isso o texto diz "(por fora)".
- **Sagrada Família:** o casal pagou 25 € por pessoa para entrar (fala do vlog, 26:00). O "0 euros" vale para a **vista** de fora, que é o que aparece.
- **Montjuïc:** o parque e os mirantes são livres; o MNAC e o Castelo cobram entrada. A imagem é o terraço externo.
- **Arco, Cidadela, Rambla e Muro do Beijo:** espaços públicos abertos.

## Conferir antes de postar

1. O volume do `keen` na escuta (ninguém ouviu o arquivo pelo repositório; Pendência 18).
2. Se o texto do Edits cobre algo importante (rostos, o Arco no gancho). Sugestão: texto na metade de cima, entre y ≈ 300 e 900.
3. **Sagrada:** o recorte 9:16 do plano horizontal pega as torres sem o topo das agulhas. Se preferir a basílica inteira, há o plano frontal de 1576–1580 s do vlog.
