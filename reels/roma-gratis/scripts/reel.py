"""Reel "Ir pra Roma é muito caro" · REV1, duas versões de gancho.

Mesmo estilo do Reel de Barcelona (reels/barcelona-gratis/, REV3), pedido do Diego em 08/12/2026:
- gancho de 3 s com o Diego andando em terceira pessoa, 9 lugares de graça com 2,5 s cada e um take final geral de 3 s;
- sem som (faixa muda), sem keen, sem música; sem texto gravado (o Diego digita no Edits com as fontes do app);
- cor da filmagem: HEVC 10 bits HLG / BT.2020, sem conversão nem ajuste; estabilização só por translação, em 10 bits.

Versões:
    A: Diego andando até o Coliseu, entre os ciprestes (IMG_5252, 26/12/2024)
    B: Diego andando na Ponte Sant'Angelo, vira para a câmera no fim (IMG_5446, 27/12/2024)

Rodar de dentro de reels/roma-gratis/:
    python3 scripts/reel.py
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

FPS = 30
W, H = 1080, 1920
MARGEM = 1.04  # recorte 4% maior para a estabilização ter folga
WM, HM = int(round(W * MARGEM / 2) * 2), int(round(H * MARGEM / 2) * 2)
REV = "rev1"
TMP = "_tmp/rev1"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

GANCHO_TXT = "Ir pra Roma é muito caro"
# id, fonte, entrada (s), quadros, aproximação, centro y do recorte (0–1), texto para o Edits
GANCHOS = {
    "A": ("gancho_coliseu", "IMG_5252.MOV", 0.00, 90, 1.0, 0.5, GANCHO_TXT),
    "B": ("gancho_ponte", "IMG_5446.MOV", 19.00, 90, 1.0, 0.5, GANCHO_TXT),
}
MEIO = [
    ("coliseu",    "IMG_5255.MOV", 14.50, 75, 1.0, 0.5, "Coliseu (por fora) | 0 euros"),
    ("trevi",      "IMG_5067.MOV",  4.50, 75, 1.0, 0.5, "Fontana di Trevi (da praça) | 0 euros"),
    ("pantheon",   "IMG_5115.MOV",  1.00, 75, 1.0, 0.5, "Pantheon (por fora) | 0 euros"),
    ("navona",     "IMG_5133.MOV",  4.60, 75, 1.0, 0.5, "Piazza Navona | 0 euros"),
    ("santangelo", "IMG_5439.MOV",  4.20, 75, 1.0, 0.5, "Castelo de Sant'Angelo (por fora) | 0 euros"),
    ("spedro",     "IMG_5387.MOV",  3.30, 75, 1.0, 0.5, "Praça de São Pedro | 0 euros"),
    ("basilica",   "IMG_5407.MOV", 41.50, 75, 1.0, 0.5, "Basílica de São Pedro (por dentro) | 0 euros"),
    ("popolo",     "IMG_5196.MOV",  0.30, 75, 1.0, 0.5, "Piazza del Popolo | 0 euros"),
    ("pincio",     "IMG_5205.MOV",  9.30, 75, 1.0, 0.5, "Terraço do Pincio | 0 euros"),
]
# take final "bem geral": o pôr do sol sobre Roma visto do Gianicolo; aproximação para a cidade não virar uma faixa fina
FINAL = ("gianicolo", "IMG_5519.MOV", 4.50, 90, 1.40, 0.56, "")


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(" ".join(cmd) + "\n" + r.stderr[-2000:])
    return r


def dims(arq):
    j = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                       "stream=width,height:stream_side_data=rotation", "-of", "json", arq]).stdout)["streams"][0]
    rot = next((abs(int(d.get("rotation", 0))) for d in j.get("side_data_list", []) if "rotation" in d), 0)
    w, h = j["width"], j["height"]
    return (h, w) if rot in (90, 270) else (w, h)


def ler_quadros(src, t0, nq, zoom, cy):
    """Recorte 9:16 (centrado em x, centro y = cy, aproximação `zoom`), escala 1124 × 1998, 10 bits, sem mexer na cor."""
    w, h = dims(src)
    ch = min(h, w * H / W) / zoom
    ch = int(round(ch / 2) * 2)
    cw = int(round(ch * W / H / 2) * 2)
    x0 = (w - cw) // 4 * 2
    y0 = int(min(max(0, cy * h - ch / 2), h - ch)) // 2 * 2
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={WM}:{HM}:flags=lanczos,fps={FPS},format=yuv420p10le"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"], capture_output=True).stdout
    tam = WM * HM * 3 // 2
    if len(raw) // (tam * 2) < nq:
        sys.exit(f"{src}: saíram {len(raw) // (tam * 2)} quadros, esperava {nq}")
    a = np.frombuffer(raw, dtype="<u2")[: nq * tam].reshape(nq, tam)
    y = a[:, : WM * HM].reshape(nq, HM, WM)
    u = a[:, WM * HM: WM * HM * 5 // 4].reshape(nq, HM // 2, WM // 2)
    v = a[:, WM * HM * 5 // 4:].reshape(nq, HM // 2, WM // 2)
    return y, u, v, (x0, y0, cw, ch)


def estabilizar(y):
    """Translação global quadro a quadro (correlação de fase no luma reduzido), trajetória suavizada (21 quadros)."""
    esc = 4
    peq = [cv2.resize((q >> 2).astype(np.float32), (WM // esc, HM // esc), interpolation=cv2.INTER_AREA) for q in y]
    jan = cv2.createHanningWindow((WM // esc, HM // esc), cv2.CV_32F)
    cam = [(0.0, 0.0)]
    for a, b in zip(peq, peq[1:]):
        (dx, dy), _ = cv2.phaseCorrelate(a, b, jan)
        cam.append((cam[-1][0] + dx * esc, cam[-1][1] + dy * esc))
    cam = np.array(cam)
    k = 21
    pad = np.pad(cam, ((k // 2, k // 2), (0, 0)), mode="edge")
    suave = np.stack([np.convolve(pad[:, i], np.ones(k) / k, mode="valid") for i in range(2)], axis=1)
    corr = suave - cam
    mx, my = (WM - W) // 2, (HM - H) // 2
    corr[:, 0] = np.clip(corr[:, 0], -mx, mx)
    corr[:, 1] = np.clip(corr[:, 1], -my, my)
    tremor = float(np.mean(np.abs(np.diff(cam, axis=0)))) if len(cam) > 1 else 0.0
    return corr, tremor


def corte(nome, arq, t0, nq, zoom, cy):
    if os.path.exists(f"{TMP}/{nome}.mp4"):
        return
    y, u, v, rec = ler_quadros(f"fonte/{arq}", t0, nq, zoom, cy)
    corr, tremor = estabilizar(y)
    mx, my = (WM - W) // 2, (HM - H) // 2
    saida = bytearray()
    for i in range(nq):
        ox = int(round((mx - corr[i, 0]) / 2) * 2)
        oy = int(round((my - corr[i, 1]) / 2) * 2)
        saida += y[i, oy:oy + H, ox:ox + W].astype("<u2").tobytes()
        saida += u[i, oy // 2:oy // 2 + H // 2, ox // 2:ox // 2 + W // 2].astype("<u2").tobytes()
        saida += v[i, oy // 2:oy // 2 + H // 2, ox // 2:ox // 2 + W // 2].astype("<u2").tobytes()
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS),
                        *COR, "-i", "-", *X265, f"{TMP}/{nome}.mp4"], input=bytes(saida), capture_output=True)
    if p.returncode:
        sys.exit(p.stderr.decode()[-1500:])
    print(f"  {nome:15} {arq:13} {t0:6.2f} s + {nq} quadros · recorte {rec[2]}×{rec[3]} em ({rec[0]},{rec[1]}) · "
          f"tremor {tremor:4.1f} px/quadro · correção máx {np.max(np.abs(corr)):4.1f} px")


def montar(versao):
    g = GANCHOS[versao]
    ordem = [g] + MEIO + [FINAL]
    lista = f"{TMP}/lista_{versao}.txt"
    with open(lista, "w") as f:
        for c in ordem:
            f.write(f"file '{c[0]}.mp4'\n")
    total = sum(c[3] for c in ordem) / FPS
    final = f"{REV}/reel_roma-gratis_{REV}_{versao}.mp4"
    # áudio mudo (só para o app aceitar o arquivo como vídeo comum), imagem copiada sem reencodar
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}",
        "-movflags", "+faststart", final])
    tempos, t = [], 0
    for c in ordem:
        tempos.append({"id": c[0], "fonte": c[1], "entrada_s": c[2], "de": round(t / FPS, 2), "ate": round((t + c[3]) / FPS, 2),
                       "texto": c[6]})
        t += c[3]
    print(f"versão {versao}: {total:.2f} s → {final}")
    return {"arquivo": os.path.basename(final), "duracao_s": round(total, 3), "cortes": tempos}


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    print("cortes:")
    for c in list(GANCHOS.values()) + MEIO + [FINAL]:
        corte(c[0], c[1], c[2], c[3], c[4], c[5])
    out = {"cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos", "som": "nenhum (faixa muda)",
           "versoes": {v: montar(v) for v in GANCHOS}}
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
