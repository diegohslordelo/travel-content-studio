"""Reel "Tudo que fizemos de graça em Paris em um dia" · REV1.

Pedido do Diego (03/12/2026): Reel simples, só juntar as imagens; gancho de 3 s; cada ponto turístico com no máximo
2,5 s; terminar na Torre Eiffel brilhando; com o Panteão e sem o Jardim de Luxemburgo.

Mesmo método do Reel "Barcelona de graça" (reels/barcelona-gratis/, REV2/REV3, branch claude/kind-ritchie-xkru1r):
- cor da filmagem: HEVC 10 bits HLG / BT.2020, sem conversão nem tratamento;
- estabilização só por translação, em 10 bits, com folga de 4%;
- sem som (faixa muda) e sem texto gravado: o texto entra no Edits (lista em tempos.json e no QA).

O selfie do gancho (IMG_2761) foi gravado com o celular de lado e a orientação ficou errada no arquivo (toca deitado):
aqui ele é lido sem a rotação do arquivo e girado 180° no quadro bruto, o que deixa a imagem em pé.

Rodar de dentro de reels/paris-gratis/ (brutos em fonte/, fora do git):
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
MARGEM = 1.04
WM, HM = int(round(W * MARGEM / 2) * 2), int(round(H * MARGEM / 2) * 2)
REV = "rev1"
TMP = "_tmp/rev1"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

# id, fonte, entrada (s), quadros a 30 qps, foco x no quadro horizontal (None = já vertical), girar 180° o bruto, texto
CORTES = [
    ("gancho",      "IMG_2761.MOV", 1.50, 90, 0.40, True,  "Tudo que fizemos de graça em Paris em um dia"),
    ("trocadero",   "IMG_2785.MOV", 6.70, 75, 0.72, False, "Trocadéro (vista da Torre Eiffel) | 0 euros"),
    ("arco",        "IMG_2860.MOV", 0.50, 75, 0.53, False, "Arco do Triunfo (por fora) | 0 euros"),
    ("champs",      "IMG_2886.MOV", 2.80, 75, 0.50, False, "Champs-Élysées | 0 euros"),
    ("concorde",    "IMG_2906.MOV", 3.30, 75, 0.50, False, "Praça da Concórdia | 0 euros"),
    ("tulherias",   "IMG_2944.MOV", 1.00, 75, 0.48, False, "Jardim das Tulherias | 0 euros"),
    ("louvre",      "IMG_3023.MOV", 0.50, 75, 0.50, False, "Pirâmide do Louvre (por fora) | 0 euros"),
    ("terraco",     "IMG_3062.MOV", 0.50, 75, 0.20, False, "Terraço da Galeries Lafayette | 0 euros"),
    ("cupula",      "IMG_3066.MOV", 1.00, 75, 0.50, False, "Cúpula da Galeries Lafayette | 0 euros"),
    ("notredame",   "IMG_3103.MOV", 1.00, 75, 0.50, False, "Notre-Dame | 0 euros"),
    ("notre_dentro", "IMG_3115.MOV", 1.00, 75, 0.50, False, "Notre-Dame por dentro | 0 euros"),
    ("panteao",     "IMG_3133.MOV", 0.10, 75, 0.50, False, "Panteão (por fora) | 0 euros"),
    ("torre_final", "IMG_3172.MOV", 0.50, 90, None, False, "Torre Eiffel brilhando | 0 euros"),
]


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(" ".join(cmd) + "\n" + r.stderr[-2000:])
    return r


def dims(arq, girar):
    j = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                       "stream=width,height:stream_side_data=rotation", "-of", "json", arq]).stdout)["streams"][0]
    w, h = j["width"], j["height"]
    if girar:  # lido sem autorrotação: vale o quadro bruto
        return w, h
    rot = next((abs(int(d.get("rotation", 0))) for d in j.get("side_data_list", []) if "rotation" in d), 0)
    return (h, w) if rot in (90, 270) else (w, h)


def ler_quadros(src, t0, nq, fx, girar):
    """Decodifica em 10 bits (yuv420p10le), recorta 9:16 e escala para 1124 × 1998, sem mexer na cor."""
    w, h = dims(src, girar)
    pre = "hflip,vflip," if girar else ""
    crop = ""
    if w > h:
        cw = round(h * W / H); cw -= cw % 2
        x_desenho = fx * w if not girar else fx * w  # fx medido já na imagem em pé
        x0 = int(min(max(0, x_desenho - cw / 2), w - cw)) // 2 * 2
        crop = f"crop={cw}:{h}:{x0}:0,"
    vf = f"{pre}{crop}scale={WM}:{HM}:flags=lanczos,fps={FPS},format=yuv420p10le"
    cmd = ["ffmpeg", "-v", "error"] + (["-noautorotate"] if girar else []) + ["-ss", f"{t0:.3f}", "-i", src, "-an",
                                                                              "-frames:v", str(nq), "-vf", vf,
                                                                              "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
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
    """Translação global quadro a quadro (correlação de fase no luma reduzido), trajetória suavizada."""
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


def corte(nome, arq, t0, nq, fx, girar):
    y, u, v = ler_quadros(f"fonte/{arq}", t0, nq, fx, girar)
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
    print(f"  {nome:13} {arq:13} {t0:6.2f} s + {nq} quadros · tremor {tremor:4.1f} px/quadro")
    return round(tremor, 1)


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    so = set(sys.argv[1:])
    print("cortes:")
    tempos, t = [], 0
    for nome, arq, t0, nq, fx, girar, txt in CORTES:
        tremor = None
        if not so or nome in so or not os.path.exists(f"{TMP}/{nome}.mp4"):
            tremor = corte(nome, arq, t0, nq, fx, girar)
        tempos.append({"id": nome, "fonte": arq, "entrada_s": t0, "de": round(t / FPS, 2), "ate": round((t + nq) / FPS, 2),
                       "texto": txt, "tremor_px_quadro": tremor})
        t += nq
    total = t / FPS
    with open(f"{TMP}/lista.txt", "w") as f:
        for nome, *_ in CORTES:
            f.write(f"file '{nome}.mp4'\n")
    final = f"{REV}/reel_paris-gratis_{REV}.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/lista.txt",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1",
        "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}", "-movflags", "+faststart", final])
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump({"duracao_s": round(total, 3), "cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos",
                   "som": "nenhum (faixa muda)", "cortes": tempos}, f, ensure_ascii=False, indent=1)
    print(f"total {total:.2f} s → {final}")


if __name__ == "__main__":
    main()
