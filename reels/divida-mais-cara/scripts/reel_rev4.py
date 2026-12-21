"""Reel "A dívida mais cara do mundo" · REV4 · imagem (sem texto).

REV4 (Diego, 21/12/2026: "mande com um gancho mais forte... é o gancho visual"): igual à REV3, que não muda, mas a
abertura (0–5,40 s) troca o canal de Amsterdam pelos dois gritando de braços para cima na Big Thunder
(IMG_4525 a partir de 27,0 s).

REV3 (Diego, 21/12/2026: "no final você cortou um pouquinho antes"): igual à REV2, que não muda, mas termina em
59,30 s, o fim real do áudio original (a REV2 cortava em 58,50 s, no fim de "depois." pelo Whisper, e perdia
0,8 s da cauda da palavra e da música). O último corte (Veneza) fica 0,8 s mais longo.

REV2 (pedidos do Diego, 21/12/2026), parte da REV1 (`scripts/reel_rev1.py`, que não muda):
- takes do Diego andando, divididos igualmente com os da Marina (3 × 3): Disney (IMG_3445) em "financiamento",
  Bruges (IMG_2489) em "Você acredita" e o Arco do Triunfo de Barcelona (IMG_0781) em "Sempre vai ter";
  saem a Marina no Bairro Gótico (IMG_0955) e na rua de Amsterdam (IMG_2074);
- a selfie dos dois na Big Thunder Mountain (IMG_4525, o vídeo do Reel "A Disney de Paris não quer você lá",
  `reels/disney-5-dicas/`) em "mas aproveita o caminho"; a alameda de Bruges (Marina) passa para "ganhe dinheiro"
  e sai a selfie no trem (IMG_0492).

--- texto da REV1 ---

Pedido do Diego (21/12/2026): Reel inspirador de viagem com o áudio original de @rlckjoe
(https://www.instagram.com/reels/audio/40517092417904911/), só com vídeos do acervo dele e da Marina
(andando, abraçados, pontos turísticos bonitos, pôr do sol), no mesmo modelo do Reel de referência
(gancho no alto nos primeiros segundos, depois a legenda que acompanha a voz), com a fonte da série "0 euros".

- 21 cortes secos, cada um ancorado numa palavra do áudio (tempos de `../rev1/tempos.json`);
- selfies só nos trechos em que ninguém fala (pedido do Diego, 21/12/2026);
- cor da filmagem: HEVC 10 bits HLG / BT.2020, sem conversão nem ajuste (CLAUDE.md, 12: imagens sem tratamento);
- estabilização só por translação, em 10 bits (mesmo método de `reels/paris-gratis/scripts/reel_rev1.py`);
- 30 qps.

Rodar de dentro de reels/divida-mais-cara/:
    python3 scripts/reel_rev4.py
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
REV = "rev4"
TMP = "_tmp/rev4"
BASE = f"{TMP}/reel_divida_rev4_sem_texto.mp4"
DURACAO = 59.30  # REV3: fim real do áudio (cauda de "depois." e da música; depois vem o silêncio e o áudio recomeça)
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

# IMG_4525: selfie gravada com o celular de lado; entra vertical como está no arquivo, com os dois virados
# (Diego, 21/12/2026: "o take virado mesmo não tem problema"). Tela cheia, sem recorte lateral.
BT_IN, BT_FX = 45.50, 0.5

# (id, arquivo, entrada no bruto (s), início no Reel (s), foco x (0–1), aproximação, o que é · palavra do corte)
CORTES = [
    ("abertura",   "IMG_4525.mov",  27.00,  0.00, 0.5, 1.0, "Disney, os dois gritando na Big Thunder Mountain · gancho"),
    ("montjuic",   "IMG_0568.MOV",   4.30,  5.40, 0.42, 1.0, "Barcelona, Marina andando até o Palau Nacional · 'E é bem provável'"),
    ("grandplace2", "IMG_2397.MOV",  0.40,  9.68, 0.5, 1.0, "Bruxelas, praça acendendo as luzes (15/03 19h02) · 'Não tô falando'"),
    ("diego_dlp",  "IMG_3445.MOV",   0.30, 11.78, 0.5, 1.0, "Disney, Diego andando de mochila (de costas) · 'financiamento'"),
    ("florenca",   "IMG_5519.MOV",   1.00, 14.18, 0.5, 1.0, "Florença, mirante no fim de tarde · 'Eu tô falando'"),
    ("aviao",      "IMG_1369.MOV",   1.00, 17.34, 0.5, 1.0, "Chegando em Amsterdam, asa do avião · 'Ah, quando sobrar' (viajo)"),
    ("selfie_bcn", "IMG_0697-1.MOV", 0.30, 19.80, 0.5, 1.0, "Barcelona, selfie dos dois sorrindo, sem fala · 'quando o negócio' (descanso)"),
    ("selfie_bxl", "IMG_2290.MOV",   1.10, 21.92, 0.5, 1.0, "Bruxelas, selfie dos dois no Mont des Arts, sem fala · 'quando a vida' (aproveito)"),
    ("milà_noite", "IMG_1105.MOV",   0.50, 24.62, 0.5, 1.0, "Barcelona, Casa Milà acendendo (10/03 19h05) · 'Meu parceiro'"),
    ("batllo",     "IMG_1093.MOV",   0.40, 28.55, 0.5, 1.0, "Barcelona, Casa Batlló de baixo para cima · 'Mas pô' (construir)"),
    ("selfie_ams", "IMG_1691.MOV",   0.30, 31.14, 0.5, 1.0, "Amsterdam, selfie dos dois no Vondelpark, sem fala · 'Claro que tem'"),
    ("castelo",    "IMG_3536.MOV",   0.50, 33.60, 0.5, 1.0, "Disney, castelo ao entardecer (18/03 19h08) · 'Só que tem uma armadilha'"),
    ("diego_brg",  "IMG_2489.MOV",   2.50, 35.90, 0.5, 1.0, "Bruges, Diego andando na praça (de costas) · 'Você acredita'"),
    ("beco_brg",   "IMG_2427.MOV",   1.00, 38.50, 0.5, 1.0, "Bruges, Marina andando na viela · 'sem contas'"),
    ("arno",       "IMG_5634.MOV",   2.00, 40.78, 0.5, 1.0, "Florença, rio Arno no pôr do sol · 'E sabe quando'"),
    ("sol_roma",   "IMG_5206.MOV",   3.50, 43.94, 0.5, 1.0, "Roma, sol se pondo no Pincio · 'Nunca!'"),
    ("diego_arco", "IMG_0781.MOV",   2.00, 44.84, 0.5, 1.0, "Barcelona, Diego andando até o Arco do Triunfo · 'Sempre vai ter'"),
    ("ponte",      "IMG_5809.MOV",   1.00, 47.60, 0.5, 1.0, "Florença, ponte no pôr do sol · 'Então, meu parceiro'"),
    ("alameda2",   "IMG_2594.MOV",   1.50, 50.10, 0.5, 1.0, "Bruges, Marina andando na alameda · 'ganhe dinheiro'"),
    ("thunder",    "IMG_4525.mov",  BT_IN, 51.84, BT_FX, 1.0, "Disney, selfie dos dois na Big Thunder Mountain · 'mas aproveita o caminho'"),
    ("piazzale",   "IMG_5963.MOV",   3.00, 54.04, 0.5, 1.0, "Florença, horizonte no pôr do sol · 'Porque o tempo'"),
    ("veneza",     "IMG_6098.MOV",   5.00, 56.40, 0.5, 1.0, "Veneza, Grande Canal no pôr do sol · 'que você não consegue pagar depois'"),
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


def ler_quadros(src, t0, nq, zoom, fx):
    """Recorte 9:16 (foco x = fx, aproximação `zoom`), escala com margem, 10 bits, sem mexer na cor."""
    w, h = dims(src)
    ch = int(round(min(h, w * H / W) / zoom / 2) * 2)
    cw = int(round(ch * W / H / 2) * 2)
    y0 = int((h - ch) / 2) // 2 * 2
    x0 = int(min(max(0, fx * w - cw / 2), w - cw)) // 2 * 2
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={WM}:{HM}:flags=lanczos,fps={FPS},format=yuv420p10le"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"], capture_output=True).stdout
    tam = WM * HM * 3 // 2
    tem = len(raw) // (tam * 2)
    if tem < nq:
        sys.exit(f"{src}: saíram {tem} quadros, esperava {nq}")
    a = np.frombuffer(raw, dtype="<u2")[: nq * tam].reshape(nq, tam)
    y = a[:, : WM * HM].reshape(nq, HM, WM)
    u = a[:, WM * HM: WM * HM * 5 // 4].reshape(nq, HM // 2, WM // 2)
    v = a[:, WM * HM * 5 // 4:].reshape(nq, HM // 2, WM // 2)
    return y, u, v, (x0, y0, cw, ch)


def estabilizar(y):
    """Translação global quadro a quadro (correlação de fase), trajetória suavizada (21 quadros)."""
    esc = 4
    peq = [cv2.resize((q >> 2).astype(np.float32), (WM // esc, HM // esc), interpolation=cv2.INTER_AREA) for q in y]
    jan = cv2.createHanningWindow((WM // esc, HM // esc), cv2.CV_32F)
    cam = [(0.0, 0.0)]
    for a, b in zip(peq, peq[1:]):
        (dx, dy), _ = cv2.phaseCorrelate(a, b, jan)
        cam.append((cam[-1][0] + dx * esc, cam[-1][1] + dy * esc))
    cam = np.array(cam)
    k = min(21, len(cam) // 2 * 2 - 1)
    pad = np.pad(cam, ((k // 2, k // 2), (0, 0)), mode="reflect", reflect_type="odd")
    suave = np.stack([np.convolve(pad[:, i], np.ones(k) / k, mode="valid") for i in range(2)], axis=1)
    corr = suave - cam
    mx, my = (WM - W) // 2, (HM - H) // 2
    corr[:, 0] = np.clip(corr[:, 0], -mx, mx)
    corr[:, 1] = np.clip(corr[:, 1], -my, my)
    tremor = float(np.mean(np.abs(np.diff(cam, axis=0)))) if len(cam) > 1 else 0.0
    return corr, tremor


def corte(nome, arq, t0, nq, fx, zoom):
    if os.path.exists(f"{TMP}/{nome}.mp4") and os.path.exists(f"{TMP}/{nome}.json"):
        with open(f"{TMP}/{nome}.json") as f:
            return json.load(f)
    y, u, v, rec = ler_quadros(f"fonte/{arq}", t0, nq, zoom, fx)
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
    medida = {"recorte": f"{rec[2]}x{rec[3]} em ({rec[0]},{rec[1]})", "tremor_px_quadro": round(tremor, 2),
              "correcao_max_px": round(float(np.max(np.abs(corr))), 1)}
    with open(f"{TMP}/{nome}.json", "w") as f:
        json.dump(medida, f)
    print(f"  {nome:12} {arq:15} {t0:6.2f} s + {nq:3} quadros · tremor {tremor:4.1f} px/quadro")
    return medida


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    inicios = [round(c[3] * FPS) for c in CORTES] + [round(DURACAO * FPS)]
    tempos = []
    for n, c in enumerate(CORTES):
        nq = inicios[n + 1] - inicios[n]
        m = corte(c[0], c[1], c[2], nq, c[4], c[5])
        tempos.append({"id": c[0], "fonte": c[1], "entrada_s": c[2], "de": round(inicios[n] / FPS, 3),
                       "ate": round(inicios[n + 1] / FPS, 3), "descricao": c[6], **m})
    with open(f"{TMP}/lista.txt", "w") as f:
        for c in CORTES:
            f.write(f"file '{c[0]}.mp4'\n")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/lista.txt", "-c:v", "copy", "-tag:v", "hvc1",
        "-t", f"{DURACAO:.3f}", BASE])
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump({"fps": FPS, "cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos",
                   "duracao_s": DURACAO, "cortes": tempos}, f, ensure_ascii=False, indent=1)
    print(f"{DURACAO:.2f} s → {BASE}")


if __name__ == "__main__":
    main()
