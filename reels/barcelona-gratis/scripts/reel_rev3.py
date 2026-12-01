"""Reel "Ir pra Barcelona é muito caro" · REV3, duas versões.

Muda em relação à REV2 (pedidos do Diego, 01/12/2026):
- gancho de 3 s (era 2,5 s), em duas versões:
    A: Diego andando de costas até o Arco do Triunfo (IMG_0781, a mesma da REV2, agora 4,00–7,00 s);
    B: selfie do Diego com a Marina na Sagrada Família (IMG_1203, enviada por ele, 0,00–3,00 s);
- take final de 3 s, "bem geral" de Barcelona: a vista do Park Güell (vlog exportado, 1846,30–1849,30 s), com a cidade,
  o mar e Montjuïc. O plano tem uma panorâmica para a esquerda que revela a Sagrada Família: o recorte 9:16 fica parado
  no lado esquerdo do quadro e a câmera faz a revelação sozinha. Aproximação de 1,25× ancorada embaixo, para a cidade
  ocupar ~30% da tela em vez de uma faixa fina sob o céu.

Todo o resto é a REV2: mesmos cortes de 2,5 s, cor da filmagem (HEVC 10 bits HLG / BT.2020, sem conversão), sem som,
sem texto gravado (o texto entra no Edits).

Rodar de dentro de reels/barcelona-gratis/:
    python3 scripts/reel_rev3.py
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import reel_rev2 as r2  # noqa: E402

FPS, W, H = r2.FPS, r2.W, r2.H
REV = "rev3"
TMP = "_tmp/rev3"

GANCHOS = {
    "A": ("gancho_andando", "IMG_0781.MOV", 4.00, 90, 0.52),
    "B": ("gancho_selfie", "IMG_1203.mov", 0.00, 90, None),
}
MEIO = [c for c in r2.CORTES if c[0] != "gancho"]  # Sagrada … Milà, iguais à REV2
FINAL = ("parkguell", "vlog_sparse.mov", 1846.30, 90)
TEXTO = {"gancho_andando": "Ir pra Barcelona é muito caro", "gancho_selfie": "Ir pra Barcelona é muito caro", "parkguell": ""}


def gravar(nome, y, u, v, ox, oy, w_in):
    """Recorta W × H de cada quadro (offset por quadro, pares) e codifica em HEVC 10 bits HLG."""
    saida = bytearray()
    for i in range(len(y)):
        x, yy = int(ox[i]), int(oy[i])
        saida += y[i, yy:yy + H, x:x + W].astype("<u2").tobytes()
        saida += u[i, yy // 2:yy // 2 + H // 2, x // 2:x // 2 + W // 2].astype("<u2").tobytes()
        saida += v[i, yy // 2:yy // 2 + H // 2, x // 2:x // 2 + W // 2].astype("<u2").tobytes()
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS),
                        *r2.COR, "-i", "-", *r2.X265, f"{TMP}/{nome}.mp4"], input=bytes(saida), capture_output=True)
    if p.returncode:
        sys.exit(p.stderr.decode()[-1500:])


def corte_normal(nome, arq, t0, nq, fx):
    if os.path.exists(f"{TMP}/{nome}.mp4"):
        return
    y, u, v = r2.ler_quadros(f"fonte/{arq}", t0, nq, fx)
    corr, tremor = r2.estabilizar(y)
    mx, my = (r2.WM - W) // 2, (r2.HM - H) // 2
    ox = [int(round((mx - c) / 2) * 2) for c in corr[:, 0]]
    oy = [int(round((my - c) / 2) * 2) for c in corr[:, 1]]
    gravar(nome, y, u, v, ox, oy, r2.WM)
    print(f"  {nome:15} {arq:16} {t0:8.2f} s + {nq} quadros · tremor {tremor:4.1f} px/quadro")


def corte_final(nome, arq, t0, nq, x_rel, zoom):
    """Recorte 9:16 fixo (x_rel = borda esquerda relativa), aproximação `zoom` ancorada embaixo, estabilização da REV2."""
    if os.path.exists(f"{TMP}/{nome}.mp4"):
        return
    src = f"fonte/{arq}"
    w, h = r2.dims(src)
    ch = int(round(h / zoom / 2) * 2)
    cw = int(round(ch * W / H / 2) * 2)
    x0 = int(min(max(0, x_rel * w), w - cw)) // 2 * 2
    y0 = h - ch
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={r2.WM}:{r2.HM}:flags=lanczos,fps={FPS},format=yuv420p10le"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"], capture_output=True).stdout
    wm, hm = r2.WM, r2.HM
    tam = wm * hm * 3 // 2
    if len(raw) < nq * tam * 2:
        sys.exit(f"{nome}: quadros insuficientes")
    a = np.frombuffer(raw, dtype="<u2")[: nq * tam].reshape(nq, tam)
    y = a[:, : wm * hm].reshape(nq, hm, wm)
    u = a[:, wm * hm: wm * hm * 5 // 4].reshape(nq, hm // 2, wm // 2)
    v = a[:, wm * hm * 5 // 4:].reshape(nq, hm // 2, wm // 2)
    corr, tremor = r2.estabilizar(y)
    mx, my = (wm - W) // 2, (hm - H) // 2
    ox = [int(round((mx - c) / 2) * 2) for c in corr[:, 0]]
    oy = [int(round((my - c) / 2) * 2) for c in corr[:, 1]]
    gravar(nome, y, u, v, ox, oy, wm)
    print(f"  {nome:15} {arq:16} {t0:8.2f} s + {nq} quadros · recorte x {x0}–{x0 + cw}, y {y0}–{h} · tremor {tremor:4.1f} px/quadro")


def montar(versao):
    g = GANCHOS[versao]
    ordem = [(g[0], g[3])] + [(c[0], c[3]) for c in MEIO] + [(FINAL[0], FINAL[3])]
    lista = f"{TMP}/lista_{versao}.txt"
    with open(lista, "w") as f:
        for nome, _ in ordem:
            f.write(f"file '{nome}.mp4'\n")
    total = sum(n for _, n in ordem) / FPS
    final = f"{REV}/reel_barcelona-gratis_{REV}_{versao}.mp4"
    r2.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}",
           "-movflags", "+faststart", final])
    tempos, t = [], 0
    textos = {c[0]: c[5] for c in MEIO} | TEXTO
    for nome, n in ordem:
        tempos.append({"id": nome, "de": round(t / FPS, 2), "ate": round((t + n) / FPS, 2), "texto": textos.get(nome, "")})
        t += n
    print(f"versão {versao}: {total:.2f} s → {final}")
    return {"arquivo": os.path.basename(final), "duracao_s": round(total, 3), "cortes": tempos}


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    print("cortes:")
    for nome, arq, t0, nq, fx in GANCHOS.values():
        corte_normal(nome, arq, t0, nq, fx)
    for nome, arq, t0, nq, fx, _ in MEIO:
        corte_normal(nome, arq, t0, nq, fx)
    corte_final(*FINAL, x_rel=0.0, zoom=1.25)
    out = {"cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos", "som": "nenhum (faixa muda)",
           "versoes": {v: montar(v) for v in GANCHOS}}
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
