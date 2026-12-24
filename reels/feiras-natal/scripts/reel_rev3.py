"""Reel "Feiras de Natal na Europa" · REV3: a REV2 + 3 s com a CTA do Reel Amsterdam grátis REV6 (texto_rev6.py: mesmos textos, tamanhos,
contornos, entrelinha e posição). Só a cena nova é renderizada; a REV2 entra sem recompressão.
Rodar de dentro de reels/feiras-natal/: python3 scripts/reel_rev3.py"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_rev2 import BRANCO, FPS, H, TAGS, W, estabilizado, fonte  # noqa: E402

CENA = ("fonte/IMG_5230.MOV", 15.95, 90, 1.12, 0.48)
# texto, peso, tamanho, contorno, entrelinha
CTA = [("Salva pra sua viagem", "ExtraBold", 62, 5, .98), ("Segue @primeirodiaem", "ExtraBold", 62, 5, .98),
       ("Toda cidade tem um primeiro dia.", "SemiBold", 40, 4, 1.1)]
BASE_Y = 1390
FINAL = "rev3/reel_feiras-natal_rev3.mp4"


def camada():
    passos = [round(t * e) for _, _, t, _, e in CTA]
    y = BASE_Y - sum(passos) - sum(round(c[2] * .25) for c in CTA[1:])
    t, s = Image.new("RGBA", (W, H)), Image.new("L", (W, H))
    for i, ((txt, peso, tam, cont, _), p) in enumerate(zip(CTA, passos)):
        y += round(tam * .25) if i else 0
        f, yb = fonte(peso, tam), y + round(p * .8)
        ImageDraw.Draw(t).text((W // 2, yb), txt, font=f, fill=BRANCO, anchor="ms", stroke_width=cont, stroke_fill=(0, 0, 0, 255))
        ImageDraw.Draw(s).text((W // 2, yb + 4), txt, font=f, fill=255, anchor="ms", stroke_width=cont + 2, stroke_fill=255)
        y += p
    fundo = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    fundo.putalpha(s.filter(ImageFilter.GaussianBlur(10)).point(lambda a: int(a * .75)))
    return Image.alpha_composite(fundo, t)


def main():
    os.makedirs("_tmp", exist_ok=True)
    camada().save("_tmp/cta.png")
    hlg = "format=gbrap16le,zscale=tin=bt709:min=gbr:pin=bt709:rin=pc:t=arib-std-b67:m=bt2020nc:p=bt2020:r=tv:npl=1000,format=yuva444p10le"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS), *TAGS,
                            "-i", "-", "-i", "_tmp/cta.png", "-filter_complex",
                            f"[1:v]{hlg}[c];[0:v][c]overlay=format=yuv444p10:alpha=straight,format=yuv420p10le[v]", "-map", "[v]",
                            "-c:v", "libx265", "-preset", "medium", "-crf", "16", "-profile:v", "main10", "-tag:v", "hvc1", "-x265-params",
                            "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error", *TAGS,
                            "_tmp/cta.mp4"], stdin=subprocess.PIPE)
    for pl in estabilizado(*CENA):
        enc.stdin.write(b"".join(np.ascontiguousarray(a).tobytes() for a in pl))
    enc.stdin.close()
    assert enc.wait() == 0
    with open("_tmp/lista.txt", "w") as f:
        f.write("file '../_tmp/rev2_v.mp4'\nfile '../_tmp/cta.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "rev2/reel_feiras-natal_rev2.mp4", "-an", "-c", "copy", "-tag:v", "hvc1", "_tmp/rev2_v.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "_tmp/lista.txt", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "128k", "-t", "11.5",
                    "-movflags", "+faststart", FINAL], check=True)
    ver = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "10", "-i", FINAL, "-vf", ver, "-frames:v", "1", "rev3/print_3_cta.png"], check=True)


if __name__ == "__main__":
    main()
