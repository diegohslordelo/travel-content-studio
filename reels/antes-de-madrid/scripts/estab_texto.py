"""Mede, quadro a quadro, a posição do texto (rótulos, gancho e legenda) num render só de texto (fundo preto).
Uso: python3 estab_texto.py <props.json> <pasta_de_quadros> [prefixo]
Para cada elemento, enquanto o conteúdo dele não muda (depois da animação de entrada), a caixa dos pixels claros
tem que ficar parada. Relata a variação máxima (px) do topo, da base, da esquerda e da direita."""
import json, os, sys
import numpy as np
from PIL import Image

props, pasta = sys.argv[1], sys.argv[2]
p = json.load(open(props))
fps = p["fps"]
arqs = sorted(f for f in os.listdir(pasta) if f.endswith((".jpeg", ".jpg", ".png")))
cache = {}


def quadro(n):
    if n not in cache:
        im = np.asarray(Image.open(os.path.join(pasta, arqs[n])).convert("L"), dtype=np.uint8)
        cache.clear()
        cache[n] = im
    return cache[n]


def caixa(im, y0, y1, x0=0, x1=1080, lim=150):
    a = im[max(0, y0):y1, x0:x1] > lim
    ys = np.where(a.any(1))[0]
    xs = np.where(a.any(0))[0]
    if len(ys) == 0:
        return None
    return (y0 + ys[0], y0 + ys[-1], x0 + xs[0], x0 + xs[-1])


def mede(nome, q0, q1, y0, y1):
    cx = []
    for n in range(q0, q1 + 1):
        if n >= len(arqs):
            break
        c = caixa(quadro(n), y0, y1)
        if c:
            cx.append((n, c))
    if len(cx) < 2:
        return None
    a = np.array([c for _, c in cx])
    var = (a.max(0) - a.min(0)).tolist()
    return {"elemento": nome, "quadros": f"{cx[0][0]}–{cx[-1][0]}", "n": len(cx),
            "var_topo": var[0], "var_base": var[1], "var_esq": var[2], "var_dir": var[3],
            "topo": int(a[:, 0].min())}


res = []
rot = p["rotulos"]
for r in rot:
    q0 = int(round((r["em"] + 0.25) * fps))
    q1 = int(round(r["ate"] * fps)) - 2
    # outros rótulos ativos no mesmo intervalo e abaixo deste limitam a faixa
    y1 = r["y"] + int(r["tam"] * 0.55)
    for o in rot:
        if o is r or o["em"] >= r["ate"] or o["ate"] <= r["em"]:
            continue
        if o["y"] > r["y"]:
            y1 = min(y1, o["y"] - 10)
    # mede só a borda de cima do rótulo (topo das maiúsculas); um rótulo que entra depois, abaixo, não interfere
    m = mede("rótulo " + r["texto"], q0, q1, r["y"] - 60, y1)
    if m:
        res.append(m)

g = p["gancho"]
for i, ln in enumerate(g["linhas"]):
    fim_ln = g["linhas"][i + 1]["em"] if i + 1 < len(g["linhas"]) else g["fim"]
    q0 = int(round((ln["em"] + 0.25) * fps))
    q1 = int(round(fim_ln * fps)) - 1
    # o bloco do gancho inteiro, enquanto nenhuma linha nova entra
    m = mede(f"gancho até '{ln['texto']}'", q0, q1, 0, 1180)
    if m:
        res.append(m)

Y = p["legendaY"]
for L in p["legendas"]:
    # a legenda acende palavra a palavra: a caixa dos pixels claros não muda, porque branco e âmbar são claros
    q0 = int(round(L["ini"] * fps)) + 2
    q1 = int(round(L["fim"] * fps)) - 2
    txt = " ".join(w["t"] for w in L["p"])
    m = mede("legenda " + txt, q0, q1, Y - 140, Y + 120)
    if m:
        res.append(m)

pior = sorted(res, key=lambda m: -max(m["var_topo"], m["var_base"], m["var_esq"], m["var_dir"]))
out = {"elementos": len(res), "max_var_px": max(max(m["var_topo"], m["var_base"], m["var_esq"], m["var_dir"]) for m in res),
       "piores": pior[:12], "todos": res}
print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])
if len(sys.argv) > 3:
    json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
