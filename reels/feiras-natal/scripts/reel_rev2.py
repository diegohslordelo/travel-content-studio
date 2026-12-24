"""Reel "Feiras de Natal na Europa" · REV2: vídeo no lugar das fotos, sem keen, lista só com cidade e data, só feiras gratuitas.
Rodar de dentro de reels/feiras-natal/: python3 scripts/reel_rev2.py
Cor: HLG 10 bits do iPhone, sem conversão; texto entra no HLG com o branco a 100% do sinal. Estabilização: mesma do Reel Natal em Roma."""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, REV = 1080, 1920, 30, "rev2"
NOME = f"{REV}/reel_feiras-natal_{REV}"
FONTE = "fontes_texto/Montserrat[wght].ttf"
TAGS = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
BRANCO, AMARELO = (255, 255, 255, 255), (0xFF, 0xC2, 0x1A, 255)  # amarelo: tokens V2, color.signal.500
# clipe, início (s), quadros, zoom da estabilização, foco vertical
CENAS = [("fonte/IMG_5230.MOV", 0.2, 75, 1.12, 0.46), ("fonte/IMG_5240.MOV", 0.6, 180, 1.10, 0.47)]
GANCHO = ["TÁ NA EUROPA?", "FEIRAS DE NATAL", "DE GRAÇA"]
GANCHO_2 = "Abertas depois do dia 25"
LISTA = [("Budapeste", "13/11 a 01/01"), ("Paris", "14/11 a 03/01"), ("Bruxelas", "27/11 a 03/01"),
         ("Viena", "06/11 a 06/01"), ("Praga", "28/11 a 06/01")]


def fonte(peso, tam):
    f = ImageFont.truetype(FONTE, tam)
    f.set_variation_by_name(peso)
    return f


def camada(linhas):
    """linhas: [(y da base, fonte, contorno, [(texto, cor), ...])], cada uma centrada em x 540."""
    t, s = Image.new("RGBA", (W, H)), Image.new("L", (W, H))
    dt, ds = ImageDraw.Draw(t), ImageDraw.Draw(s)
    for y, f, c, partes in linhas:
        esp = 24
        x = W / 2 - (sum(f.getlength(p) for p, _ in partes) + esp * (len(partes) - 1)) / 2
        if x - c < 72 or W - x + c > 952 or y - f.size < 240 or y > 1440:
            sys.exit(f"fora da zona segura: {partes}")
        for p, cor in partes:
            dt.text((x, y), p, font=f, fill=cor, anchor="ls", stroke_width=c, stroke_fill=(0, 0, 0, 255))
            ds.text((x, y + 4), p, font=f, fill=255, anchor="ls", stroke_width=c + 2, stroke_fill=255)
            x += f.getlength(p) + esp
    fundo = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    fundo.putalpha(s.filter(ImageFilter.GaussianBlur(10)).point(lambda a: int(a * .75)))
    return Image.alpha_composite(fundo, t)


def ler(arq, ini, n, w, h, fmt="yuv420p10le", vf=""):
    d = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ini:.4f}", "-i", arq, "-an", "-vf", f"fps={FPS},{vf}format={fmt}",
                          "-frames:v", str(n), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    y, c = w * h, w * h // 4
    for k in range(n):
        if fmt == "gray":
            b = np.frombuffer(d.stdout.read(y), np.uint8)
            assert len(b) == y, f"faltou quadro {k} em {arq}"
            yield b.reshape(h, w)
        else:
            b = np.frombuffer(d.stdout.read((y + 2 * c) * 2), np.uint16)
            assert len(b) == y + 2 * c, f"faltou quadro {k} em {arq}"
            yield b[:y].reshape(h, w), b[y:y + c].reshape(h // 2, w // 2), b[y + c:].reshape(h // 2, w // 2)
    d.stdout.close()
    d.wait()


def estabilizado(arq, ini, n, z, fy):
    red = list(ler(arq, ini, n, 540, 960, "gray", "scale=540:960:flags=area,"))
    tj = np.zeros((n, 3))
    for k in range(1, n):
        tj[k] = tj[k - 1]
        p0 = cv2.goodFeaturesToTrack(red[k - 1], 400, 0.01, 12)
        p1, ok, _ = cv2.calcOpticalFlowPyrLK(red[k - 1], red[k], p0, None)
        ok = ok.ravel() == 1
        M, _ = cv2.estimateAffinePartial2D(p0.reshape(-1, 2)[ok], p1.reshape(-1, 2)[ok])
        if M is not None:
            tj[k] += [M[0, 2] + (M[0, 0] - 1) * 270 + M[0, 1] * 480, M[1, 2] + M[1, 0] * 270 + (M[1, 1] - 1) * 480,
                      np.arctan2(M[1, 0], M[0, 0])]
    s = 12
    r = 3 * s
    ker = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    ker /= ker.sum()
    i = np.arange(n)

    def pad(v):
        return np.concatenate([2 * v[0] - np.interp(np.arange(r, 0, -1), i, v), v,
                               2 * v[-1] - np.interp(n - 1 - np.arange(1, r + 1), i, v)])
    d = tj - np.stack([np.convolve(pad(tj[:, j]), ker, "valid") for j in range(3)], 1)
    lim = np.array([540 * (0.5 - 0.5 / z) * .9, 960 * (min(fy, 1 - fy) - 0.5 / z) * .9, 0.012])
    uso = float((np.abs(d) / lim).max())
    d = np.clip(d, -lim, lim)

    def tremor(v):
        return float(np.abs(np.diff(v[:, :2], 2, axis=0)).mean() * 2)
    print(f"{arq}: tremor {tremor(tj):.2f} -> {tremor(tj - d):.2f} px por quadro; folga usada {uso:.0%}", flush=True)
    for k, pl in enumerate(ler(arq, ini, n, 2160, 3840)):
        out = []
        for P, f in zip(pl, (1, 2, 2)):
            co, si, w, h = np.cos(d[k, 2]), np.sin(d[k, 2]), W // f, H // f
            R = np.array([[co, -si], [si, co]]) * 2 / z
            t = np.array([2160 / f / 2, 3840 / f * fy]) + d[k, :2] * 4 / f - R @ np.array([w / 2, h / 2])
            out.append(cv2.warpAffine(cv2.blur(P, (2, 2)), np.column_stack([R, t]), (w, h),
                                      flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT))
        yield out


def main():
    os.makedirs("_tmp", exist_ok=True)
    os.makedirs(f"{REV}/qa_frames", exist_ok=True)
    g, g2, l = fonte("ExtraBold", 78), fonte("SemiBold", 44), fonte("ExtraBold", 54)
    camada([(340 + i * 78, g, 7, [(t, BRANCO)]) for i, t in enumerate(GANCHO)]
           + [(340 + 3 * 78 - 8, g2, 4, [(GANCHO_2, BRANCO)])]).save("_tmp/g.png")
    camada([(304 + i * 72, l, 5, [(c, BRANCO), (d, AMARELO)]) for i, (c, d) in enumerate(LISTA)]).save("_tmp/l.png")
    total, corte = sum(c[2] for c in CENAS), CENAS[0][2]
    hlg = "format=gbrap16le,zscale=tin=bt709:min=gbr:pin=bt709:rin=pc:t=arib-std-b67:m=bt2020nc:p=bt2020:r=tv:npl=1000,format=yuva444p10le"
    fc = (f"[1:v]{hlg}[g];[2:v]{hlg}[l];[0:v][g]overlay=format=yuv444p10:alpha=straight:enable='lt(n,{corte})'[x];"
          f"[x][l]overlay=format=yuv444p10:alpha=straight:enable='gte(n,{corte})',format=yuv420p10le[v]")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS), *TAGS,
                            "-i", "-", "-i", "_tmp/g.png", "-i", "_tmp/l.png", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                            "-filter_complex", fc, "-map", "[v]", "-map", "3:a", "-c:v", "libx265", "-preset", "medium", "-crf", "16",
                            "-profile:v", "main10", "-tag:v", "hvc1", "-x265-params",
                            "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error", *TAGS,
                            "-c:a", "aac", "-b:a", "128k", "-t", f"{total / FPS:.4f}", "-movflags", "+faststart", f"{NOME}.mp4"],
                           stdin=subprocess.PIPE)
    for c in CENAS:
        for pl in estabilizado(*c):
            enc.stdin.write(b"".join(np.ascontiguousarray(a).tobytes() for a in pl))
    enc.stdin.close()
    assert enc.wait() == 0
    # prints em SDR, só para olhar
    ver = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
    for n, q in (("print_1_gancho", 30), ("print_2_lista", 200)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{NOME}.mp4", "-vf", f"select='eq(n,{q})',{ver}", "-frames:v", "1", f"{REV}/{n}.png"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{NOME}.mp4", "-vf", f"fps=2,scale=270:480,{ver},tile=9x2", "-frames:v", "1",
                    f"{REV}/qa_frames/folha.jpg"], check=True)


if __name__ == "__main__":
    main()
