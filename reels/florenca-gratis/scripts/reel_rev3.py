"""Reel "Ir pra Florença é muito caro" · REV3 · imagem (sem texto).

REV3 (pedidos do Diego de 15/12/2026, depois da REV2, que só tirou a sombra do texto):
1. "coloque pôr do sol na piazzale michelangelo e mantenha escrito até aparecer a CTA. o take do começo ficou ruim,
   selecione outro";
2. "Não sou eu no gancho, mas pode usar. [...] Pôr do sol na Piazzale Michelangelo [...] desde aquela parte que
   aparece a estátua de Davi. Aí mostra o take de Davi, depois mostra o take do pôr do sol, e aí depois vem a CTA."
O que mudou:
- gancho novo: um homem do grupo de viagem (não é o Diego; ele liberou o uso) vindo em direção à câmera numa rua do
  Oltrarno, de dia (IMG_5719, 29/12 15h09), no lugar do take noturno na Ponte alle Grazie (IMG_5980);
- 25,5–28,0 s: o Davi da Piazzale Michelangelo, o mesmo corte da REV1 (IMG_5905), agora com o texto do pôr do sol;
- 28,0–34,0 s: o pôr do sol na Piazzale (IMG_5963, 30/12 16h34), na panorâmica que chega ao Palazzo Vecchio e ao
  Duomo com o céu laranja; o texto do pôr do sol vai até 31,0 s e a CTA de 31,0 a 34,0 s;
- os outros 9 cortes são os da REV1, com as mesmas entradas.

Base da REV1:

Mesmo formato do Reel de Amsterdam na REV6 (`reels/amsterdam-gratis/`, branch `claude/kind-ritchie-xkru1r`),
pedido do Diego em 15/12/2026:
- gancho de 3 s com alguém andando em terceira pessoa (REV1: de costas, identidade não confirmada; REV3: de frente,
  não é o Diego);
- 10 lugares de graça com 2,5 s cada (o que se paga para entrar só aparece por fora, pela fachada);
- final de 6 s num plano geral, com a CTA nos últimos 3 s;
- sem comida: nenhum plano de alguém comendo em Florença tem preço registrado (ver QA_REV1.md);
- sem som (faixa muda), sem keen, sem música;
- cor da filmagem: HEVC 10 bits HLG / BT.2020, sem conversão nem ajuste; estabilização só por translação, em 10 bits;
- 30 qps, a taxa dos brutos de Florença (iPhone 13 Pro, 30/1; os de 29,97 qps ganham 1 quadro repetido a cada ~33 s).

Os brutos de Florença são verticais (2160 × 3840, com marca de rotação): o recorte 9:16 usa o foco `fx` (0–1) e a
aproximação de cada corte. O texto é gravado depois, por `texto_rev3.py`, que lê o arquivo que este script gera.

Rodar de dentro de reels/florenca-gratis/:
    python3 scripts/reel_rev3.py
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
REV = "rev3"
TMP = "_tmp/rev3"
BASE = f"{TMP}/reel_florenca-gratis_rev3_sem_texto.mp4"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

# id, fonte, entrada (s), quadros, aproximação, foco x do recorte (0–1), centro y do recorte (0–1), texto
GANCHO = ("gancho_rua", "IMG_5719.MOV", 18.90, 90, 1.0, 0.5, 0.5, "AH, MAS FLORENÇA É MUITO CARA...")
MEIO = [
    ("duomo",        "IMG_5560.MOV", 2.30, 75, 1.0, 0.5, 0.5, "Duomo de Florença | 0 euros"),
    ("ponte_vecchio", "IMG_5648.MOV", 1.00, 75, 2.4, 0.64, 0.48, "Ponte Vecchio | 0 euros"),
    ("signoria",     "IMG_5582.MOV", 0.20, 75, 1.0, 0.5, 0.5, "Piazza della Signoria | 0 euros"),
    ("duomo_dentro", "IMG_5832.MOV", 4.00, 75, 1.0, 0.5, 0.5, "Duomo por dentro | 0 euros"),
    ("loggia",       "IMG_5587.MOV", 9.00, 75, 1.0, 0.5, 0.5, "Loggia dei Lanzi | 0 euros"),
    ("arno_sol",     "IMG_5811.MOV", 1.00, 75, 1.0, 0.5, 0.5, "Pôr do sol no Arno | 0 euros"),
    ("campanario",   "IMG_5560.MOV", 6.00, 75, 1.0, 0.5, 0.5, "Campanário de Giotto (por fora) | 0 euros"),
    ("rampe",        "IMG_5892.MOV", 8.30, 75, 1.0, 0.5, 0.5, "Rampas do Poggi | 0 euros"),
    ("palazzo",      "IMG_5583.MOV", 2.30, 75, 1.0, 0.5, 0.5, "Palazzo Vecchio (por fora) | 0 euros"),
    ("piazzale",     "IMG_5905.MOV", 8.00, 75, 1.0, 0.5, 0.5, "Pôr do sol na Piazzale Michelangelo | 0 euros"),
]
GIRAR_180 = set()  # nenhum clipe de Florença usado aqui foi gravado de cabeça para baixo
# final: o pôr do sol na Piazzale, na panorâmica que chega ao Palazzo Vecchio e ao Duomo; o texto do pôr do sol continua
# até 31,0 s (pedido do Diego) e a CTA vai de 31,0 a 34,0 s
FINAL = ("final_sol", "IMG_5963.MOV", 18.80, 180, 1.0, 0.5, 0.5, "28,0–31,0 s: Pôr do sol na Piazzale Michelangelo | 31,0–34,0 s: CTA")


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


def ler_quadros(src, t0, nq, zoom, fx, cy):
    """Recorte 9:16 (foco x = fx, centro y = cy, aproximação `zoom`), escala 1124 × 1998, 10 bits, sem mexer na cor."""
    w, h = dims(src)
    ch = min(h, w * H / W) / zoom
    ch = int(round(ch / 2) * 2)
    cw = int(round(ch * W / H / 2) * 2)
    x0 = int(min(max(0, fx * w - cw / 2), w - cw)) // 2 * 2
    y0 = int(min(max(0, cy * h - ch / 2), h - ch)) // 2 * 2
    gira = "hflip,vflip," if os.path.basename(src) in GIRAR_180 else ""
    vf = f"{gira}crop={cw}:{ch}:{x0}:{y0},scale={WM}:{HM}:flags=lanczos,fps={FPS},format=yuv420p10le"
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
    """Translação global quadro a quadro (correlação de fase no luma reduzido), trajetória suavizada (21 quadros).

    As pontas da trajetória são estendidas em linha reta (reflexão ímpar), e não repetidas: num plano com panorâmica, a
    repetição faria a trajetória suave "atrasar" no começo e no fim do corte e a correção bater no limite da margem."""
    esc = 4
    peq = [cv2.resize((q >> 2).astype(np.float32), (WM // esc, HM // esc), interpolation=cv2.INTER_AREA) for q in y]
    jan = cv2.createHanningWindow((WM // esc, HM // esc), cv2.CV_32F)
    cam = [(0.0, 0.0)]
    for a, b in zip(peq, peq[1:]):
        (dx, dy), _ = cv2.phaseCorrelate(a, b, jan)
        cam.append((cam[-1][0] + dx * esc, cam[-1][1] + dy * esc))
    cam = np.array(cam)
    k = 21
    pad = np.pad(cam, ((k // 2, k // 2), (0, 0)), mode="reflect", reflect_type="odd")
    suave = np.stack([np.convolve(pad[:, i], np.ones(k) / k, mode="valid") for i in range(2)], axis=1)
    corr = suave - cam
    no_limite = int(np.sum((np.abs(corr[:, 0]) > (WM - W) // 2) | (np.abs(corr[:, 1]) > (HM - H) // 2)))
    mx, my = (WM - W) // 2, (HM - H) // 2
    corr[:, 0] = np.clip(corr[:, 0], -mx, mx)
    corr[:, 1] = np.clip(corr[:, 1], -my, my)
    tremor = float(np.mean(np.abs(np.diff(cam, axis=0)))) if len(cam) > 1 else 0.0
    return corr, tremor, no_limite


def corte(nome, arq, t0, nq, zoom, fx, cy):
    if os.path.exists(f"{TMP}/{nome}.mp4") and os.path.exists(f"{TMP}/{nome}.json"):
        with open(f"{TMP}/{nome}.json") as f:
            return json.load(f)
    y, u, v, rec = ler_quadros(f"fonte/{arq}", t0, nq, zoom, fx, cy)
    corr, tremor, no_limite = estabilizar(y)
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
    medida = {"recorte": f"{rec[2]}x{rec[3]} em ({rec[0]},{rec[1]})", "tremor_px_quadro": round(tremor, 2),
              "correcao_max_px": round(float(np.max(np.abs(corr))), 1),
              "quadros_no_limite": no_limite}
    with open(f"{TMP}/{nome}.json", "w") as f:
        json.dump(medida, f)
    print(f"  {nome:15} {arq:13} {t0:6.2f} s + {nq} quadros · recorte {medida['recorte']} · "
          f"tremor {tremor:4.1f} px/quadro · correção máx {medida['correcao_max_px']:4.1f} px · {no_limite} quadros no limite")
    return medida


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    ordem = [GANCHO] + MEIO + [FINAL]
    medidas = {}
    print("cortes:")
    for c in ordem:
        m = corte(*c[:7])
        if m:
            medidas[c[0]] = m
    lista = f"{TMP}/lista.txt"
    with open(lista, "w") as f:
        for c in ordem:
            f.write(f"file '{c[0]}.mp4'\n")
    total = sum(c[3] for c in ordem) / FPS
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c:v", "copy", "-tag:v", "hvc1",
        "-t", f"{total:.3f}", BASE])
    tempos, t = [], 0
    for c in ordem:
        tempos.append({"id": c[0], "fonte": c[1], "entrada_s": c[2], "aproximacao": c[4], "foco_x": c[5],
                       "de": round(t / FPS, 2), "ate": round((t + c[3]) / FPS, 2), "texto": c[7], **medidas.get(c[0], {})})
        t += c[3]
    out = {"fps": FPS, "cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos", "som": "nenhum (faixa muda)",
           "duracao_s": round(total, 3), "cortes": tempos}
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"{total:.2f} s → {BASE}")


if __name__ == "__main__":
    main()
