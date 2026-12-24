"""Capa 1080 × 1920: foto do Diego (IMG_5239, Christmas World à noite) sem tratamento, com NATAL EM ROMA em Anton, como no gancho."""
import io, os
from fontTools.ttLib import TTFont
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
t = TTFont(f"{REPO}/design-system/remotion/node_modules/@fontsource/anton/files/anton-latin-400-normal.woff"); t.flavor = None
buf = io.BytesIO(); t.save(buf)
im = Image.open(f"{AQUI}/../fonte/fotos/IMG_5239.jpg"); icc = im.info.get("icc_profile"); im = im.convert("RGB")
if icc:
    im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"))
im = im.crop((170, 0, 170 + 1152, 2048)).resize((1080, 1920), Image.LANCZOS)
camada = Image.new("RGBA", im.size); d = ImageDraw.Draw(camada); y = 250
for texto, tam, cor in (("NATAL", 330, "#FFFFFF"), ("EM ROMA", 240, "#E0AE5C")):
    buf.seek(0); f = ImageFont.truetype(io.BytesIO(buf.getvalue()), tam); x0, y0, x1, y1 = d.textbbox((0, 0), texto, font=f)
    d.text((72 - x0, y - y0), texto, font=f, fill=cor); print(texto, "x", 72, 72 + x1 - x0, "y", y, y + y1 - y0); y += y1 - y0 + 44
alfa = camada.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7))
im.paste((0, 0, 0), (0, 6), alfa); im.paste(camada, (0, 0), camada)
im.save(f"{AQUI}/capa_roma-natal_rev1.jpg", quality=94, subsampling=0)
