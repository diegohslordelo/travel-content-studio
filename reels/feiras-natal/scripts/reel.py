"""Reel "Feiras de Natal na Europa" · REV1 (prévia em SDR). Rodar de dentro de reels/feiras-natal/:
    python3 scripts/reel.py quadros   # só os prints
    python3 scripts/reel.py video     # prints + prévia em MP4
Padrão de texto: o do Reel Amsterdam grátis REV6 (Montserrat; contorno e sombra só nas letras)."""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
CORTE, FIM = 2.5, 10.0
REV = "rev1"
FONTE = "fontes_texto/Montserrat[wght].ttf"
KEEN = "../../design-system/sons/externos/keen.wav"
BRANCO, AMARELO, PRETO = (255, 255, 255), (0xFF, 0xC2, 0x1A), (0, 0, 0)  # amarelo: tokens V2, color.signal.500
CX, X0, X1 = W // 2, 136, 944  # bloco de 808 px centrado em x 540, dentro da zona segura (72–944 · 256–1440)

GANCHO = ["TÁ NA EUROPA?", "NÃO PERDE ESSAS", "FEIRAS DE NATAL"]
GANCHO_2 = "Abertas depois do dia 25"
TITULO = "Feiras de Natal: abre e fecha"
CTA = "Manda pra quem tá na Europa"
# cidade, feira, datas, bandeira (v = faixas verticais, h = horizontais, cz = tcheca); ordem: a que fecha primeiro
LISTA = [
    ("Budapeste", "Basílica", "13/11 a 01/01", ("h", "#CD2A3E", "#FFFFFF", "#436F4D")),
    ("Paris", "Tuileries", "14/11 a 03/01", ("v", "#0055A4", "#FFFFFF", "#EF4135")),
    ("Bruxelas", "Centro", "27/11 a 03/01", ("v", "#000000", "#FAE042", "#ED2939")),
    ("Viena", "Schönbrunn", "06/11 a 06/01", ("h", "#ED2939", "#FFFFFF", "#ED2939")),
    ("Praga", "Cidade Velha", "28/11 a 06/01", ("cz", "#FFFFFF", "#D7141A", "#11457E")),
    ("Roma", "Villa Borghese", "28/11 a 10/01", ("v", "#009246", "#FFFFFF", "#CE2B37")),
]
ENTRA, PASSO_T = 0.15, 0.2  # a lista entra linha a linha em 1,2 s e fica até o fim

_f = {}


def fonte(peso, tam):
    if (peso, tam) not in _f:
        _f[peso, tam] = ImageFont.truetype(FONTE, tam)
        _f[peso, tam].set_variation_by_name(peso)
    return _f[peso, tam]


class Camada:
    def __init__(self):
        self.t, self.s = Image.new("RGBA", (W, H)), Image.new("L", (W, H))

    def texto(self, x, y, txt, peso, tam, cor, cont, anc):
        f = fonte(peso, tam)
        cx = ImageDraw.Draw(self.t)
        cx.text((x, y), txt, font=f, fill=cor, anchor=anc, stroke_width=cont, stroke_fill=PRETO)
        ImageDraw.Draw(self.s).text((x, y + 4), txt, font=f, fill=255, anchor=anc, stroke_width=cont + 2, stroke_fill=255)
        b = cx.textbbox((x, y), txt, font=f, anchor=anc, stroke_width=cont)
        if b[0] < 72 or b[2] > 952 or b[1] < 256 or b[3] > 1440:
            sys.exit(f"fora da zona segura: {txt!r} {b}")
        return b

    def bandeira(self, x, y, w, h, b):
        e = 4
        im = Image.new("RGB", (w * e, h * e))
        d = ImageDraw.Draw(im)
        if b[0] == "cz":
            d.rectangle((0, 0, w * e, h * e // 2), fill=b[1])
            d.rectangle((0, h * e // 2, w * e, h * e), fill=b[2])
            d.polygon([(0, 0), (w * e // 2, h * e // 2), (0, h * e)], fill=b[3])
        else:
            for i, c in enumerate(b[1:]):
                d.rectangle((i * w * e // 3, 0, w * e, h * e) if b[0] == "v" else (0, i * h * e // 3, w * e, h * e), fill=c)
        ImageDraw.Draw(self.t).rectangle((x - 3, y - 3, x + w + 2, y + h + 2), fill=PRETO)
        self.t.paste(im.resize((w, h), Image.LANCZOS), (x, y))

    def fim(self):
        fundo = Image.new("RGBA", (W, H), PRETO)
        fundo.putalpha(self.s.filter(ImageFilter.GaussianBlur(10)).point(lambda a: int(a * .75)))
        return Image.alpha_composite(fundo, self.t)


def camada_gancho():
    c, y = Camada(), 1050
    for l in GANCHO:
        c.texto(CX, y, l, "ExtraBold", 78, BRANCO, 7, "ms")
        y += 78
    c.texto(CX, y - 8, GANCHO_2, "SemiBold", 48, AMARELO, 4, "ms")
    return c.fim()


def camadas_lista():
    """[(segundo de entrada, camada)]"""
    out = []
    c = Camada()
    c.texto(CX, 310, TITULO, "SemiBold", 44, BRANCO, 4, "ms")
    out.append((CORTE, c.fim()))
    y = 390
    for i, (cid, feira, data, b) in enumerate(LISTA):
        c = Camada()
        c.bandeira(X0, y - 38, 63, 42, b)
        c.texto(X0 + 86, y, cid, "ExtraBold", 54, BRANCO, 5, "ls")
        c.texto(X0 + 86, y + 42, feira, "SemiBold", 34, BRANCO, 4, "ls")
        c.texto(X1, y + 14, data, "ExtraBold", 52, AMARELO, 5, "rs")
        out.append((CORTE + ENTRA + i * PASSO_T, c.fim()))
        y += 108
    c = Camada()
    c.texto(CX, 1424, CTA, "ExtraBold", 48, BRANCO, 5, "ms")
    out.append((CORTE + ENTRA + len(LISTA) * PASSO_T, c.fim()))
    return out


FOTOS = {  # arquivo, x do centro do recorte (0–1), zoom inicial e final
    "a": ("fonte/IMG_5236.jpg", 0.46, 1.0, 1.05), "b": ("fonte/IMG_5239.jpg", 0.425, 1.0, 1.04)}
_im = {}


def foto(qual, p):
    arq, fx, z0, z1 = FOTOS[qual]
    if qual not in _im:
        _im[qual] = ImageOps.exif_transpose(Image.open(arq)).convert("RGB")
    im = _im[qual]
    z = z0 + (z1 - z0) * p
    h = im.height / z
    w = h * W / H
    x = min(max(fx * im.width - w / 2, 0), im.width - w)
    y = im.height - h  # ancorado embaixo: a árvore não sobe para a lista
    return im.transform((W, H), Image.AFFINE, (w / W, 0, x, 0, h / H, y), Image.BICUBIC)


def quadro(t, g, ls):
    if t < CORTE:
        q, cs = foto("a", t / CORTE), [(0, g)]
    else:
        q, cs = foto("b", (t - CORTE) / (FIM - CORTE)), ls
    q = q.convert("RGBA")
    for de, c in cs:
        if t >= de - 1e-6:
            q.alpha_composite(c)
    return q.convert("RGB")


def main():
    g, ls = camada_gancho(), camadas_lista()
    quadro(1.0, g, ls).save(f"{REV}/print_1_gancho.png")
    quadro(6.0, g, ls).save(f"{REV}/print_2_lista.png")
    if "video" not in sys.argv:
        return
    dly = round((CORTE - 0.96) * 1000)  # pico do keen (0,96 s do arquivo) no corte
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", KEEN, "-filter_complex",
                          f"[1:a]aresample=48000,volume=-6dB,adelay={dly}:all=1,apad,atrim=0:{FIM}[a]",
                          "-map", "0:v", "-map", "[a]", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709",
                          "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-t", str(FIM), "-movflags", "+faststart",
                          f"{REV}/previa_feiras-natal_rev1.mp4"], stdin=subprocess.PIPE)
    for i in range(round(FIM * FPS)):
        p.stdin.write(quadro(i / FPS, g, ls).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg falhou")


if __name__ == "__main__":
    os.makedirs(REV, exist_ok=True)
    main()
