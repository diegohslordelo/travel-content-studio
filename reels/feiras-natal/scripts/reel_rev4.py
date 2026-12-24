"""Reel "Feiras de Natal na Europa" · REV4: a REV3 com "Endereço na legenda" abaixo da lista. Três cenas renderizadas em paralelo.
Rodar de dentro de reels/feiras-natal/: python3 scripts/reel_rev4.py"""
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_rev2 as r2  # noqa: E402
import reel_rev3 as r3  # noqa: E402

# a cena da lista começa em 0,0 s (era 0,6): termina antes de a ponta da árvore chegar em "Endereço na legenda"
CENAS = [r2.CENAS[0], (r2.CENAS[1][0], 0.0, *r2.CENAS[1][2:]), r3.CENA]
DURACAO = 11.5
FINAL = "rev4/reel_feiras-natal_rev4.mp4"
AVISO = "Endereço na legenda"
HLG = "format=gbrap16le,zscale=tin=bt709:min=gbr:pin=bt709:rin=pc:t=arib-std-b67:m=bt2020nc:p=bt2020:r=tv:npl=1000,format=yuva444p10le"


def camadas():
    g, g2, l, a = r2.fonte("ExtraBold", 78), r2.fonte("SemiBold", 44), r2.fonte("ExtraBold", 54), r2.fonte("SemiBold", 40)
    r2.camada([(340 + i * 78, g, 7, [(t, r2.BRANCO)]) for i, t in enumerate(r2.GANCHO)]
              + [(340 + 3 * 78 - 8, g2, 4, [(r2.GANCHO_2, r2.BRANCO)])]).save("_tmp/c0.png")
    r2.camada([(304 + i * 72, l, 5, [(c, r2.BRANCO), (d, r2.AMARELO)]) for i, (c, d) in enumerate(r2.LISTA)]
              + [(304 + 5 * 72 - 4, a, 4, [(AVISO, r2.BRANCO)])]).save("_tmp/c1.png")
    r3.camada().save("_tmp/c2.png")


def cena(k):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{r2.W}x{r2.H}", "-r", str(r2.FPS), *r2.TAGS,
                            "-i", "-", "-i", f"_tmp/c{k}.png", "-filter_complex",
                            f"[1:v]{HLG}[c];[0:v][c]overlay=format=yuv444p10:alpha=straight,format=yuv420p10le[v]", "-map", "[v]",
                            "-c:v", "libx265", "-preset", "medium", "-crf", "16", "-profile:v", "main10", "-tag:v", "hvc1", "-x265-params",
                            "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error", *r2.TAGS,
                            f"_tmp/v{k}.mp4"], stdin=subprocess.PIPE)
    for pl in r2.estabilizado(*CENAS[k]):
        enc.stdin.write(b"".join(np.ascontiguousarray(a).tobytes() for a in pl))
    enc.stdin.close()
    assert enc.wait() == 0


def main():
    os.makedirs("_tmp", exist_ok=True)
    camadas()
    with ProcessPoolExecutor(3) as ex:
        list(ex.map(cena, [int(k) for k in sys.argv[1:]] or range(3)))  # ex.: "1" refaz só a lista
    with open("_tmp/lista.txt", "w") as f:
        f.writelines(f"file 'v{k}.mp4'\n" for k in range(3))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "_tmp/lista.txt", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "128k", "-t", str(DURACAO),
                    "-movflags", "+faststart", FINAL], check=True)
    ver = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "6.6", "-i", FINAL, "-vf", ver, "-frames:v", "1", f"{os.path.dirname(FINAL)}/print_2_lista.png"], check=True)


if __name__ == "__main__":
    main()
