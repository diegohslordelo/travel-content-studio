"""Conferência quadro a quadro: texto em cima de rosto e texto que treme.
Compara a prévia com texto (_tmp/prev_com.mp4) e a sem texto (_tmp/prev_sem.mp4, props semTexto), as duas em 540 × 960:
a diferença é a máscara do texto. O rosto sai do detector do OpenCV, quadro a quadro, na versão sem texto.
Roda de dentro de rev1/:  python3 scripts/conferir_rosto.py"""
import json, sys
from multiprocessing import Pool
sys.path.insert(0, "_tmp/cv4")  # opencv 4 (o 5 não traz mais o detector): pip install --target _tmp/cv4 opencv-python-headless==4.12.0.88
import cv2, numpy as np
cv2.setNumThreads(1)
P = json.load(open("_tmp/public/props.json", encoding="utf-8")); FPS = P["fps"]; N = P["quadros"]
CENA = lambda q: next(c for c in P["cenas"] if c["ini_q"] <= q < c["fim_q"])
GR = [(round(g["ini"] * FPS + .499), round(g["fim"] * FPS + .499), " ".join(w["texto"] for w in g["palavras"])) for g in P["legendas"]]


def parte(ab):
    a, b = ab
    c, s = cv2.VideoCapture("_tmp/prev_com.mp4"), cv2.VideoCapture("_tmp/prev_sem.mp4")
    c.set(cv2.CAP_PROP_POS_FRAMES, a); s.set(cv2.CAP_PROP_POS_FRAMES, a)
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    out = []
    for q in range(a, b):
        ok1, fc = c.read(); ok2, fs = s.read()
        if not (ok1 and ok2): break
        m = (np.abs(fc.astype(np.int16) - fs).max(axis=2) > 45).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        rostos = [tuple(int(v) for v in r) for r in det.detectMultiScale(cv2.cvtColor(fs, cv2.COLOR_BGR2GRAY), 1.12, 6, minSize=(60, 60))]
        cob = [(r, float(m[r[1]:r[1] + r[3], r[0]:r[0] + r[2]].mean())) for r in rostos]
        cena = CENA(q); yl = 450 if cena.get("layout") == "split" and cena["tipo"] != "fala" else 660
        f = (np.abs(fc.astype(np.int16) - fs).max(axis=2) > 90)[yl - 17:yl + 18]; xs = np.where(f.sum(0) > 1)[0]; ys = np.where(f.sum(1) > 2)[0]
        cx = (int(xs[0]), int(xs[-1]), int(ys[0]), int(ys[-1])) if len(xs) and len(ys) else None
        out.append((q, cob, cx))
    return out


if __name__ == "__main__":
    k = 4; lim = [N * i // k for i in range(k + 1)]
    with Pool(k) as p: R = [x for l in p.map(parte, list(zip(lim, lim[1:]))) for x in l]
    print("quadros conferidos:", len(R), "de", N)
    por = {}
    for q, cob, _ in R:
        d = por.setdefault(CENA(q)["id"], {"n": 0, "com_rosto": 0, "ruins": [], "caixas": []}); d["n"] += 1
        if cob: d["com_rosto"] += 1; d["caixas"].append(max(cob, key=lambda z: z[0][2])[0])
        for r, v in cob:
            if v > 0.012: d["ruins"].append((q, [2 * z for z in r], round(v, 3)))
    for i, d in por.items():
        cx = np.median(np.array(d["caixas"]), axis=0).astype(int) * 2 if d["caixas"] else None
        print(f"{i:<15} {d['n']:4d} q · rosto em {d['com_rosto']:4d} · rosto (x,y,l,a) {cx} · texto no rosto: {len(d['ruins'])} q", d["ruins"][:1] + d["ruins"][-1:] if d["ruins"] else "")
    B = {q: c for q, _, c in R}; tremem = []
    for a, b, t in GR:
        # dentro do mesmo grupo e da mesma cena, a caixa do texto não pode mudar
        for c in P["cenas"]:
            i, f = max(a, c["ini_q"]), min(b, c["fim_q"], N)
            L = [B[q] for q in range(i, f) if B.get(q)]
            if len(L) > 2:
                v = np.ptp(np.array(L), axis=0) * 2
                if v.max() > 6: tremem.append((t, c["id"], v.tolist()))
    print("grupos de legenda:", len(GR), "· com caixa que varia mais de 6 px:", tremem)
