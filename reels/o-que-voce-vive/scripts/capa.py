"""Capa do Reel "O que você vive" (1080 × 1920). Pedido do Diego (26/12/2026): take de Itacaré, uma frase que resuma o
vídeo e a mesma fonte do vídeo (Montserrat), igual ao título do Reel "A dívida mais cara do mundo".

Montserrat ExtraBold em caixa-alta, branco com contorno preto, sem sombra nem caixa, destaque em Amarelo Chegada
#FFC21A, centrado em x 540, linhas de até 808 px. Imagem sem tratamento de cor. Texto e pessoa dentro do corte 3:4 da
grade (y 240–1680).

Rodar de dentro de reels/o-que-voce-vive/:  python3 scripts/capa.py
"""
import subprocess

from PIL import Image, ImageDraw, ImageFont

W, H, LARG = 1080, 1920, 808
SAIDA = "rev2/capa_o-que-voce-vive_rev2.jpg"
QUADRO_S = 8.84  # plano aberto, rosto virado para a câmera, sorrindo
LINHAS = [("DAQUI VOCÊ", (255, 255, 255)), ("SÓ LEVA", (255, 255, 255)), ("O QUE VIVE", (0xFF, 0xC2, 0x1A))]
TAM, CONT, TOPO, PASSO = 114, 9, 1312, 118


def main():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(QUADRO_S), "-i", "fonte/itacare_prancha.mp4", "-frames:v", "1",
                    "_tmp/capa.png"], check=True)
    im = Image.open("_tmp/capa.png").convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("fontes_texto/Montserrat[wght].ttf", TAM)
    f.set_variation_by_name("ExtraBold")
    for i, (t, cor) in enumerate(LINHAS):
        y = TOPO + i * PASSO + round(TAM * 0.7)
        cx = d.textbbox((W / 2, y), t, font=f, anchor="ms", stroke_width=CONT)
        assert cx[2] - cx[0] <= LARG and cx[1] >= 240 and cx[3] <= 1680, (t, cx)
        d.text((W / 2, y), t, font=f, fill=cor, anchor="ms", stroke_width=CONT, stroke_fill=(0, 0, 0))
    im.save(SAIDA, quality=95, subsampling=0)


main()
