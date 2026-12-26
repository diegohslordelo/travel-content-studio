"""Reel "O que você vive" · REV2 · legenda gravada na imagem e áudio.

REV2: mesma legenda e mesmo áudio da REV1, sobre a imagem nova (`scripts/reel_rev2.py`).

Modelo do Reel de referência (@soniamarsantos): sem título; uma frase curta por vez, inteira, em uma linha só
trocando com a fala. Altura y 1250, a do Reel anterior: no centro exato (y 960) a legenda cobria os olhos nas selfies. Fonte e estilo aprovados na série "0 euros": Montserrat ExtraBold, branco com contorno
preto, sem caixa nem sombreado; a palavra dita fica em Amarelo Chegada (CLAUDE.md 12). Centrado em x 540.

Tempos: alinhamento forçado palavra a palavra (`rev1/alinhamento.json`) sobre a transcrição do Whisper large-v3; não
foi ouvido por ninguém. Áudio: só o do Reel original, sem keen nem outro efeito.

Rodar de dentro de reels/o-que-voce-vive/:  python3 scripts/texto_rev2.py
"""
import importlib.util
import json
import subprocess
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("tx", "../divida-mais-cara/scripts/texto_rev1.py")
tx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tx)

FPS, W, H = 30, 1080, 1920
QUADROS = 995
BASE = "_tmp/rev2/sem_texto.mp4"
REF = "fonte/referencia.mp4"
TAM, CONT, CENTRO_Y = 54, 5, 1250
GRUPOS = """O dia que você perceber
que a única coisa
que você vai levar daqui
é o que você vive,
você vai começar a viver
umas coisas direito.
Tem muita coisa
que a gente não
percebe, cara.
Tipo,
olha o quão massa é
sair de casa
e voltar pra casa bem.
Tudo certinho.
Com você
e com as pessoas
que você gosta.
Ah, mas quem vê,
a vida é só felicidade.
É claro que
não é só felicidade, cara.
Tem um monte
de coisa ruim,
um monte de problema.
E você vai ter que
aprender a lidar
com tudo isso.
Mas e aí?
Você vai levar isso aí
como dor
ou como aprendizado?""".split("\n")


def estados():
    al = json.load(open("rev1/alinhamento.json"))
    f = tx.fonte("ExtraBold", TAM)
    i, grupos = 0, []
    for g in GRUPOS:
        ps = []
        for p in g.split():
            a = al[i]
            i += 1
            if tx.norm(a["w"]) != tx.norm(p):
                sys.exit(f"alinhamento: {p!r} × {a['w']!r}")
            s = a["s"]
            # confiança baixa no alinhamento: início pelo Whisper e pela pausa
            if a["w"] == "você" and abs(s - 5.28) < 0.01:
                s = 6.12
            if a["w"] == "olha":
                s = 11.00
            ps.append((p, s, a["e"]))
        grupos.append(ps)
    if i != len(al):
        sys.exit("sobrou palavra sem legenda")
    out = []
    for n, g in enumerate(grupos):
        txt = " ".join(p for p, *_ in g)
        larg = f.getlength(txt)
        if larg + 2 * CONT > 808:
            sys.exit(f"linha larga demais ({larg:.0f}): {txt}")
        pos, x = [], W / 2 - larg / 2
        for p, *_ in g:
            pos.append(x)
            x += f.getlength(p + " ")
        ini = 0 if n == 0 else g[0][1]
        prox = grupos[n + 1][0][1] if n + 1 < len(grupos) else QUADROS / FPS
        fim = min(prox, g[-1][2] + 0.6)
        marcos = [ini] + [s for _, s, _ in g[1:]] + [fim]
        for k in range(len(g)):
            itens = [(g[j][0], f, tx.AMARELO if j == k else tx.BRANCO, CONT, pos[j], CENTRO_Y + round(TAM * 0.35), "ls")
                     for j in range(len(g))]
            img, cx = tx.desenhar(itens)
            out.append((round(marcos[k] * FPS), round(marcos[k + 1] * FPS), img, f"{txt} [{g[k][0]}]"))
    return out


def main():
    est = estados()
    cam = [(a, b, tx.preparar(im)) for a, b, im, _ in est if b > a]
    final, previa = "rev2/reel_vive_rev2.mp4", "rev2/reel_vive_rev2_previa.mp4"
    dur = f"{QUADROS / FPS:.3f}"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS),
                            *tx.COR, "-i", "-", "-i", REF, "-map", "0:v", "-map", "1:a", *tx.X265, "-c:a", "aac", "-b:a", "192k",
                            "-t", dur, "-movflags", "+faststart", final], stdin=subprocess.PIPE)
    tam = W * H * 3
    for i in range(QUADROS):
        buf = dec.stdout.read(tam)
        if len(buf) < tam:
            sys.exit(f"base acabou no quadro {i}")
        for a, b, c in cam:
            if a <= i < b:
                q = np.frombuffer(buf, "<u2").copy()
                tx.aplicar(q, c)
                buf = q.tobytes()
        enc.stdin.write(buf)
    enc.stdin.close()
    if enc.wait() or dec.wait():
        sys.exit("ffmpeg falhou")
    tm = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=720:1280"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-vf", tm, "-c:v", "libx264", "-crf", "21", "-c:a", "copy",
                    "-movflags", "+faststart", previa], check=True)
    with open("rev2/textos.json", "w") as f:
        json.dump([{"de": round(a / FPS, 3), "ate": round(b / FPS, 3), "texto": t} for a, b, _, t in est], f, ensure_ascii=False, indent=1)
    print(final, len(est), "estados")


if __name__ == "__main__":
    main()
