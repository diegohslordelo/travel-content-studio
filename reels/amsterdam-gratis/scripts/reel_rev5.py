"""Reel "Ir pra Amsterdam é muito caro" · REV5.

REV5 (pedido do Diego, 14/12/2026: "Troque o vídeo de Marina, coloque ela COMENDO [...] alterne os vídeos de comida,
porque tá um seguido do outro [...] E adicione um take também da Museumplein"):
- Fabel Friet: sai a IMG_1817-1 (ela só pegava a batata); entra a IMG_1817 de 19,0 a 21,5 s, a batata entrando na boca
  (girada 180°, recorte centrado nela, fx 0,50);
- comida alternada: Fabel Friet passa para o 4º lugar, entre a Munttoren e os canais à noite; o stroopwafel fica no
  10º, logo depois do Mercado Albert Cuyp, onde foi comprado;
- entra a Museumplein de verdade (IMG_1394: o espelho d'água e o gramado até o Concertgebouw); o plano da IMG_1648
  volta a se chamar Rijksmuseum (por fora).
Ficam 12 cortes de 2,5 s no meio: 3 + 30 + 6 = 39 s, com os últimos 3 s (36–39 s) livres para a CTA.

--- REV4 ---

REV4 (pedido do Diego, 14/12/2026: "Mude o take do Vondelpark, procure um melhor. No Fabel Friet, coloque a Marina provando"):
- Vondelpark: sai o chafariz (IMG_1734); entra o coreto no lago (IMG_1729);
- Fabel Friet: sai o Diego (IMG_1817); entra a Marina provando a batata (IMG_1817-1, já vertical).
O resto é igual à REV3.

--- REV3 ---

REV3 (pedido do Diego, 14/12/2026, parte da REV2):
- Munttoren: a IMG_1482 ficou torta; troca pela IMG_1481 (mesmo lugar, torre reta);
- entra um take dos canais à noite (IMG_2078);
- entra o Diego comendo stroopwafel no Albert Cuyp (IMG_1615-1) e comendo a batata da Fabel Friet (IMG_1817);
- sai o Bloemenmarkt; entra a Museumplein (o plano do Rijksmuseum, que é filmado da Museumplein);
- continua o final de 6 s, com os últimos 3 s livres para a CTA.
A IMG_1817 foi gravada de cabeça para baixo sem marca de rotação: ela é girada 180° (GIRAR_180) antes do recorte.

--- REV2 ---

REV2 (pedido do Diego, 14/12/2026: "deixe um espaço de 3 segundos no final para uma CTA"): igual à REV1, mas o take
final do canal passa de 3 s para 6 s, no mesmo plano contínuo. Os últimos 3 s (28,5–31,5 s) ficam livres para a CTA,
que o Diego põe no Edits. Os cortes de 1 a 10 são os mesmos da REV1 e são lidos de _tmp/rev1 quando já existem.

--- REV1 ---

Mesmo formato do Reel de Roma (reels/roma-gratis/, REV1), pedido do Diego em 14/12/2026:
- gancho de 3 s com o Diego andando em terceira pessoa, 9 lugares de graça com 2,5 s cada e um take final geral de 3 s;
- o que se paga para entrar só aparece por fora (fachada);
- sem som (faixa muda), sem keen, sem música; sem texto gravado (o Diego digita no Edits com as fontes do app);
- cor da filmagem: HEVC 10 bits HLG / BT.2020, sem conversão nem ajuste; estabilização só por translação, em 10 bits;
- 24 qps, a taxa dos brutos de Amsterdam (em 30 qps os quadros repetidos dariam engasgo).

Os brutos são quase todos horizontais (3840 × 2160): o recorte 9:16 usa o foco horizontal `fx` (0–1) de cada corte.

Rodar de dentro de reels/amsterdam-gratis/:
    python3 scripts/reel_rev5.py
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

FPS = 24
W, H = 1080, 1920
MARGEM = 1.04  # recorte 4% maior para a estabilização ter folga
WM, HM = int(round(W * MARGEM / 2) * 2), int(round(H * MARGEM / 2) * 2)
REV = "rev5"
TMP = "_tmp/rev1"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

GANCHO_TXT = "Ir pra Amsterdam é muito caro"
# id, fonte, entrada (s), quadros, aproximação, foco x do recorte (0–1), centro y do recorte (0–1), texto para o Edits
GANCHOS = {
    "A": ("gancho_ponte", "IMG_1722.MOV", 8.00, 72, 1.0, 0.43, 0.5, GANCHO_TXT),
}
MEIO = [
    ("canais",       "IMG_1794.MOV",    2.00, 60, 1.0, 0.45, 0.5, "Canais de Amsterdam | 0 euros"),
    ("dam",          "IMG_1421.MOV",    4.50, 60, 1.0, 0.42, 0.5, "Praça Dam | 0 euros"),
    ("munttoren2",   "IMG_1481.MOV",    0.00, 60, 1.0, 0.69, 0.5, "Munttoren | 0 euros"),
    ("fabel_comendo", "IMG_1817.MOV",  19.00, 60, 1.0, 0.50, 0.5, "Batata da Fabel Friet | 6,95 euros"),
    ("canais_noite", "IMG_2078.MOV",    2.70, 60, 1.2, 0.50, 0.62, "Canais à noite | 0 euros"),
    ("amstel",       "IMG_1403.MOV",    3.00, 60, 1.0, 0.70, 0.5, "Rio Amstel | 0 euros"),
    ("museumplein",  "IMG_1394.MOV",    0.10, 60, 1.5, 0.51, 0.56, "Museumplein | 0 euros"),
    ("rijks",        "IMG_1648.MOV",    1.50, 60, 1.15, 0.36, 0.62, "Rijksmuseum (por fora) | 0 euros"),
    ("albertcuyp",   "IMG_1581.MOV",    0.00, 60, 1.0, 0.55, 0.5, "Mercado Albert Cuyp | 0 euros"),
    ("stroopwafel",  "IMG_1615-1.MOV",  1.50, 60, 1.0, 0.45, 0.5, "Stroopwafel no Albert Cuyp | 3,50 euros"),
    ("vondel_coreto", "IMG_1729.MOV",   1.00, 60, 1.0, 0.46, 0.5, "Vondelpark | 0 euros"),
    ("heineken",     "IMG_2044.MOV",    2.00, 60, 1.0, 0.60, 0.5, "Heineken Experience (por fora) | 0 euros"),
]
GIRAR_180 = {"IMG_1817.MOV"}  # gravado de cabeça para baixo, sem marca de rotação no arquivo
# take final "bem geral": canal ao entardecer, plano vertical; 6 s = 3 s de final + 3 s de espaço para a CTA
# (o plano fica estável até ~6 s: o tremor só sobe depois de 6,5 s)
FINAL = ("canal_final_cta", "IMG_2068.MOV", 0.00, 144, 1.0, 0.5, 0.5, "36,0–39,0 s: CTA")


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


def corte(nome, arq, t0, nq, zoom, fx, cy):
    if os.path.exists(f"{TMP}/{nome}.mp4"):
        return
    y, u, v, rec = ler_quadros(f"fonte/{arq}", t0, nq, zoom, fx, cy)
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
    final = f"{REV}/reel_amsterdam-gratis_{REV}.mp4"  # só uma versão: há um único take do Diego andando em terceira pessoa
    # áudio mudo (só para o app aceitar o arquivo como vídeo comum), imagem copiada sem reencodar
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}",
        "-movflags", "+faststart", final])
    tempos, t = [], 0
    for c in ordem:
        tempos.append({"id": c[0], "fonte": c[1], "entrada_s": c[2], "de": round(t / FPS, 2), "ate": round((t + c[3]) / FPS, 2),
                       "texto": c[7]})
        t += c[3]
    print(f"versão {versao}: {total:.2f} s → {final}")
    return {"arquivo": os.path.basename(final), "duracao_s": round(total, 3), "cortes": tempos}


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    print("cortes:")
    for c in list(GANCHOS.values()) + MEIO + [FINAL]:
        corte(*c[:7])
    out = {"cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos", "som": "nenhum (faixa muda)",
           "versoes": {v: montar(v) for v in GANCHOS}}
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
