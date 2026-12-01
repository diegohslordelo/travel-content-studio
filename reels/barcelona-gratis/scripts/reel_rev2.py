"""Reel "Ir pra Barcelona é muito caro" · REV2.

Muda em relação à REV1 (pedido do Diego, 01/12/2026):
- sem o `keen` (o vídeo sai sem som nenhum; o Diego põe o que quiser no Edits);
- cores o mais fiéis possível à filmagem: nada de conversão HLG → SDR. O vídeo sai em HEVC 10 bits HLG / BT.2020,
  o mesmo espaço de cor dos brutos do iPhone. Sem nitidez extra (`unsharp` da REV1 saiu).
- estabilização só por translação, feita em 10 bits (o vidstab do ffmpeg só trabalha em 8 bits e criaria degraus no céu).

Cortes, trechos e tempos: os mesmos da REV1 (../rev1/tempos.json). Sem texto gravado (o texto entra no Edits).

Rodar de dentro de reels/barcelona-gratis/:
    python3 scripts/reel_rev2.py
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

FPS = 30
W, H = 1080, 1920
MARGEM = 1.04  # recorte 4% maior para a estabilização ter folga (o mesmo zoom da REV1)
WM, HM = int(round(W * MARGEM / 2) * 2), int(round(H * MARGEM / 2) * 2)
REV = "rev2"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

# id, fonte, entrada (s), quadros, foco x no quadro horizontal (None = já vertical), texto (para o Edits)
CORTES = [
    ("gancho",      "IMG_0781.MOV",      4.00, 75, 0.52, "Ir pra Barcelona é muito caro"),
    ("sagrada",     "vlog_sparse.mov", 1572.80, 75, 0.42, "Vista da Sagrada Família | 0 euros"),
    ("montjuic",    "IMG_0584.MOV",      1.00, 75, 0.50, "Montjuïc | 0 euros"),
    ("barceloneta", "IMG_0690_2.MOV",   15.00, 75, 0.62, "Barceloneta | 0 euros"),
    ("arco",        "IMG_0778.MOV",      0.05, 75, None, "Arco do Triunfo | 0 euros"),
    ("cidadela",    "IMG_0723.MOV",      4.50, 75, 0.45, "Parque da Cidadela | 0 euros"),
    ("rambla",      "IMG_1032-1.MOV",    0.30, 75, None, "La Rambla | 0 euros"),
    ("beijo",       "IMG_0899.MOV",      0.00, 75, None, "Muro do Beijo | 0 euros"),
    ("catedral",    "IMG_0912.MOV",      0.80, 75, None, "Catedral de Barcelona (por fora) | 0 euros"),
    ("batllo",      "IMG_1086.MOV",      0.50, 37, None, "Casa Batlló e Casa Milà (por fora) | 0 euros"),
    ("mila",        "IMG_1099.MOV",      2.00, 38, None, ""),
]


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


def ler_quadros(src, t0, nq, fx):
    """Decodifica o trecho em 10 bits (yuv420p10le), recortado em 9:16 e escalado para 1124 × 1998, sem mexer na cor."""
    w, h = dims(src)
    crop = ""
    if w > h:
        cw = round(h * W / H); cw -= cw % 2
        x0 = int(min(max(0, fx * w - cw / 2), w - cw))
        crop = f"crop={cw}:{h}:{x0}:0,"
    vf = f"{crop}scale={WM}:{HM}:flags=lanczos,fps={FPS},format=yuv420p10le"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"], capture_output=True).stdout
    tam = WM * HM * 3 // 2
    n = len(raw) // (tam * 2)
    if n < nq:
        sys.exit(f"{src}: saíram {n} quadros, esperava {nq}")
    a = np.frombuffer(raw, dtype="<u2")[: nq * tam].reshape(nq, tam)
    y = a[:, : WM * HM].reshape(nq, HM, WM)
    u = a[:, WM * HM: WM * HM * 5 // 4].reshape(nq, HM // 2, WM // 2)
    v = a[:, WM * HM * 5 // 4:].reshape(nq, HM // 2, WM // 2)
    return y, u, v


def estabilizar(y):
    """Translação global quadro a quadro (correlação de fase no luma reduzido), trajetória suavizada, correção em pixels pares."""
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


def corte(nome, arq, t0, nq, fx):
    y, u, v = ler_quadros(f"fonte/{arq}", t0, nq, fx)
    corr, tremor = estabilizar(y)
    mx, my = (WM - W) // 2, (HM - H) // 2
    saida = bytearray()
    for i in range(nq):
        ox = int(round((mx - corr[i, 0]) / 2) * 2)
        oy = int(round((my - corr[i, 1]) / 2) * 2)
        saida += y[i, oy:oy + H, ox:ox + W].astype("<u2").tobytes()
        saida += u[i, oy // 2:oy // 2 + H // 2, ox // 2:ox // 2 + W // 2].astype("<u2").tobytes()
        saida += v[i, oy // 2:oy // 2 + H // 2, ox // 2:ox // 2 + W // 2].astype("<u2").tobytes()
    os.makedirs("_tmp/rev2", exist_ok=True)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS),
                        *COR, "-i", "-", *X265, f"_tmp/rev2/{nome}.mp4"], input=bytes(saida), capture_output=True)
    if p.returncode:
        sys.exit(p.stderr.decode()[-1500:])
    print(f"  {nome:12} {arq:16} {t0:8.2f} s + {nq} quadros · tremor médio {tremor:4.1f} px/quadro · correção máx "
          f"{np.max(np.abs(corr)):4.1f} px")
    return nq


def main():
    os.makedirs(REV, exist_ok=True)
    print("cortes:")
    tempos, t = [], 0
    for nome, arq, t0, nq, fx, txt in CORTES:
        corte(nome, arq, t0, nq, fx)
        tempos.append({"id": nome, "de": round(t / FPS, 2), "ate": round((t + nq) / FPS, 2), "texto": txt})
        t += nq
    total = t / FPS
    with open("_tmp/rev2/lista.txt", "w") as f:
        for nome, *_ in CORTES:
            f.write(f"file '{nome}.mp4'\n")
    final = f"{REV}/reel_barcelona-gratis_{REV}.mp4"
    # áudio mudo (só para o app aceitar o arquivo como vídeo comum), imagem copiada sem reencodar
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "_tmp/rev2/lista.txt",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1",
        "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}", "-movflags", "+faststart", final])
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump({"duracao_s": round(total, 3), "cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos",
                   "som": "nenhum (faixa muda)", "cortes": tempos}, f, ensure_ascii=False, indent=1)
    print(f"total {total:.2f} s → {final}")


if __name__ == "__main__":
    main()
