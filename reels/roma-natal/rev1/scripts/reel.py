"""Reel "Natal em Roma" · REV1. Roda de dentro de reels/roma-natal/rev1:
  python3 scripts/alinhar.py            tempo de cada palavra
  python3 scripts/reel.py props|audio|textos|cenas_video|video|previa|conferir
  python3 scripts/capa.py               capa
Voz, nivelamento e legenda: mesmas funções do Reel EES (branch claude/happy-pascal-7ovlvf).
Cor: HLG 10 bits do iPhone sem conversão (Diego, 19/12/2026); recorte e estabilização nos planos Y/U/V. Fotos (Display P3) e textos
SDR entram no HLG pelo BT.2408 (npl 203). O Claude não escuta áudio: a escuta é do Diego."""
import json, os, re, subprocess, sys
import cv2
import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(AQUI, "_tmp"); os.makedirs(TMP, exist_ok=True)
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
RM = os.path.join(REPO, "design-system", "remotion")
NOME = "reel_roma-natal_rev1"
SR, FPS, W, H, LARGURA_MAX = 48000, 30, 1080, 1920, 800
ler = lambda n: json.load(open(os.path.join(AQUI, n), encoding="utf-8"))
ed, cen = ler("edicao.json"), ler("cenas.json")
FONTE = os.path.normpath(os.path.join(AQUI, "../fonte"))
TAGS = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
SDR_PARA_HLG = "zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=arib-std-b67:m=bt2020nc:p=bt2020:r=tv:npl=203"
_f = {}


def sh(c, **k):
    subprocess.run(c, check=True, **k)


def fonte(tam, arq):
    if (tam, arq) not in _f:
        from fontTools.ttLib import TTFont
        from PIL import ImageFont
        ttf = os.path.join(TMP, os.path.basename(arq) + ".ttf")
        if not os.path.exists(ttf):
            t = TTFont(os.path.join(RM, "node_modules/@fontsource", arq + ".woff2")); t.flavor = None; t.save(ttf)
        _f[(tam, arq)] = ImageFont.truetype(ttf, tam)
    return _f[(tam, arq)]


def trocar(troca, w):
    return w["texto"]


FUNCIONAIS = {"de", "da", "do", "das", "dos", "a", "o", "as", "os", "e", "que", "em", "na", "no", "um", "uma", "ao", "pela", "pelo", "com", "para",
              "pra", "se", "me", "é", "seu", "sua", "suas", "nas", "como", "te", "uns"}


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def nivel_evento(x):
    """Nível de um som curto: RMS dos 100 ms mais fortes (mesma medida para voz e efeitos)."""
    n = int(0.1 * SR)
    if len(x) <= n:
        return rms_db(x)
    return float(max(rms_db(x[i:i + n]) for i in range(0, len(x) - n, n // 4)))


def medidor():
    import pyloudnorm as pyln
    return pyln.Meter(SR, block_size=0.2)


def lufs_trecho(m, x, ini, fim):
    a, b = int(ini * SR), int(fim * SR)
    y = x[a:b]
    if len(y) < int(0.4 * SR):
        y = np.pad(y, (0, int(0.4 * SR) - len(y)))
    return float(m.integrated_loudness(y))


def frases_de(palavras):
    """Frase = palavras seguidas sem pausa >= 0,22 s, sem pontuação no meio e no mesmo trecho."""
    fr, cur = [], [palavras[0]]
    for a, b in zip(palavras, palavras[1:]):
        if b["ini"] - a["fim"] >= 0.22 or a["texto"][-1] in ".,?!" or a["fala"] != b["fala"]:
            fr.append(cur)
            cur = []
        cur.append(b)
    fr.append(cur)
    return fr


def nivelar_frases(voz, palavras, limite_db=6.0):
    """Ganho por frase até o loudness mediano das frases (±6 dB), com rampa cosseno centrada na pausa (nunca na palavra)."""
    m = medidor()
    fr = frases_de(palavras)
    med = [lufs_trecho(m, voz, f[0]["ini"], f[-1]["fim"]) for f in fr]
    alvo = float(np.median(med))
    ganhos = [float(np.clip(alvo - L, -limite_db, limite_db)) for L in med]
    fronts = [0.0] + [(fr[k][-1]["fim"] + fr[k + 1][0]["ini"]) / 2 for k in range(len(fr) - 1)] + [len(voz) / SR]
    env = np.zeros(len(voz))
    for k, g in enumerate(ganhos):
        env[int(fronts[k] * SR):int(fronts[k + 1] * SR)] = g
    for k in range(1, len(fr)):
        pausa = fr[k][0]["ini"] - fr[k - 1][-1]["fim"]
        r = int(np.clip(pausa * 0.9, 0.02, 0.08) * SR / 2)
        c = int(fronts[k] * SR)
        a, b = max(0, c - r), min(len(voz), c + r)
        g0, g1 = ganhos[k - 1], ganhos[k]
        env[a:b] = g0 + (g1 - g0) * (1 - np.cos(np.linspace(0, np.pi, b - a))) / 2
    rel = [{"fala": f[0]["fala"], "ini": round(f[0]["ini"], 3), "fim": round(f[-1]["fim"], 3), "texto": " ".join(w["texto"] for w in f),
            "antes_lufs": round(L, 1), "ganho_db": round(g, 1)} for f, L, g in zip(fr, med, ganhos)]
    return voz * 10 ** (env / 20), rel


def limpa(s):
    return re.sub(r"[^\wÀ-ÿ]", "", s.lower())


def grupos_legenda(palavras, troca, quebrar_antes=()):
    """1 a 4 palavras, ~18–24 caracteres, sempre 1 linha; custo mínimo por frase (FORMATOS_REELS 6)."""
    antes = {round(resolver(x, palavras), 3) for x in quebrar_antes}
    frases, atual = [], []
    for w in palavras:
        if atual and (round(w["ini"], 3) in antes or w["fala"] != atual[-1]["fala"]):
            frases.append(atual)
            atual = []
        atual.append(w)
        if re.search(r"[.?!,:]$", w["texto"]) or w is palavras[-1]:
            frases.append(atual)
            atual = []
    # frase de uma palavra só ("Primeiro,") anda com a seguinte do mesmo trecho: nada de palavra solta na tela
    k = 0
    while k < len(frases) - 1:
        if len(frases[k]) == 1 and frases[k][0]["fala"] == frases[k + 1][0]["fala"]:
            frases[k:k + 2] = [frases[k] + frases[k + 1]]
        elif len(frases[k + 1]) == 1 and frases[k][0]["fala"] == frases[k + 1][0]["fala"] and not re.search(r"[.?!]$", frases[k][-1]["texto"]):
            frases[k:k + 2] = [frases[k] + frases[k + 1]]
        else:
            k += 1
    grupos = []
    for fr in frases:
        n = len(fr)
        custo = [0.0] + [1e9] * n
        de = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(max(0, j - 4), j):
                g = fr[i:j]
                txt = re.sub(r"[,.:]", "", " ".join(trocar(troca, x) for x in g))
                c = (len(txt) - 18) ** 2 / 20
                if fonte(66, "inter/files/inter-latin-800-normal").getlength(txt) > LARGURA_MAX:
                    c += 400
                if len(g) == 1 and n > 1:
                    c += 300
                if limpa(g[-1]["texto"]) in FUNCIONAIS and j < n:
                    c += 60
                if any(limpa(x["texto"]) == "e" for x in g[1:]):
                    c += 40
                if custo[i] + c < custo[j]:
                    custo[j], de[j] = custo[i] + c, i
        cortes, j = [], n
        while j > 0:
            cortes.append((de[j], j))
            j = de[j]
        for i, j in reversed(cortes):
            grupos.append(fr[i:j])
    out = []
    for k, g in enumerate(grupos):
        ini = g[0]["ini"] - 0.05
        fim = grupos[k + 1][0]["ini"] - 0.05 if k + 1 < len(grupos) else g[-1]["fim"] + 0.4
        fim = min(fim, g[-1]["fim"] + 0.6)
        ps = [{"texto": x["texto"] if x is not g[-1] else re.sub(r"[,.:]$", "", x["texto"]), "ini": x["ini"], "fim": x["fim"]} for x in g]
        out.append({"palavras": ps, "ini": round(ini, 3), "fim": round(fim, 3)})
    return out


def linha():
    """Trechos em quadros inteiros e palavras no tempo do Reel."""
    al = ler("transcricao_alinhada.json")
    tr, pal, q = [], [], 0
    for f in ed["trechos"]:
        n = round((f["out"] - f["in"]) * FPS)
        tr.append(dict(f, q=q, n=n))
        for w in al[f["fala"]]:
            if f["in"] <= w["ini"] < f["out"]:
                pal.append({"fala": f["fala"], "texto": w["texto"], "ini": round(q / FPS + w["ini"] - f["in"], 3), "fim": round(q / FPS + w["fim"] - f["in"], 3)})
        q += n
    assert len(pal) == sum(len(v) for v in al.values()), "palavra fora dos trechos"
    return tr, pal, q


def resolver(a, pal):
    if isinstance(a, (int, float)):
        return float(a)
    tr, _, q = linha()
    if a == "fim":
        return q / FPS + cen["cauda"]
    fala, p = a.split(":")
    if p == "^":
        return next(t["q"] for t in tr if t["fala"] == fala) / FPS
    p, _, n = p.partition("#")
    return [w for w in pal if w["fala"] == fala and limpa(w["texto"]) == p][int(n or 1) - 1]["ini"]


def cenas():
    _, pal, _ = linha()
    adianta = lambda a: 0 if a.endswith("^") or a == "fim" else 0.04
    return [dict(c, a=round((resolver(c["de"], pal) - adianta(c["de"])) * FPS), b=round((resolver(c["ate"], pal) - adianta(c["ate"])) * FPS)) for c in cen["cenas"]]


def props():
    tr, pal, q = linha()
    total = q + round(cen["cauda"] * FPS)
    cs = cenas()
    fim_g = cs[0]["b"] / FPS
    g = cen["gancho"]
    linhas = [dict(l, em=max(0, resolver(l["em"], pal) - (0.05 if l["em"] else 0))) for l in g["linhas"]]
    for l in linhas:
        larg = fonte(l["tam"], "anton/files/anton-latin-400-normal").getlength(l["texto"])
        assert larg <= 872, (l["texto"], larg)
    leg = grupos_legenda(pal, {}, cen["quebrar_antes"])
    p = {"quadros": total, "gancho": linhas, "ganchoTopo": g["topo"], "fimGancho": fim_g, "legendas": leg, "cta": dict(cen["cta"], ini_q=round((resolver(cen["cta"]["em"], pal) - 0.05) * FPS))}
    json.dump(p, open(os.path.join(TMP, "props.json"), "w"), ensure_ascii=False)
    for c in cs:
        print(f"{c['id']:12} {c['a'] / FPS:6.2f}-{c['b'] / FPS:6.2f}  {(c['b'] - c['a']) / FPS:.2f} s")
    print(f"total {total / FPS:.2f} s;", " | ".join(" ".join(w["texto"] for w in x["palavras"]) for x in leg))
    print("maior legenda", max(fonte(66, "inter/files/inter-latin-800-normal").getlength(" ".join(w["texto"] for w in x["palavras"])) for x in leg), "px")


def audio():
    import noisereduce as nr
    from scipy.signal import butter, sosfiltfilt, resample_poly
    tr, pal, q = linha()
    ler_voz = lambda a: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(FONTE, "voz", a), "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                                     capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
    arq = {f["id"]: ler_voz(f["arquivo"]) for f in ed["falas"]}
    n = int(0.3 * SR)
    # perfil de ruído: em cada arquivo, a janela mais quieta fora das falas usadas que não seja silêncio digital
    am = {}
    for k, x in arq.items():
        us = [t for t in tr if t["fala"] == k]
        jan = [x[i:i + n] for i in range(0, len(x) - n, n // 8) if not any(i / SR < t["out"] - 0.05 and (i + n) / SR > t["in"] + 0.02 for t in us)]
        jan = [j for j in jan if min(rms_db(j[a:a + n // 10]) for a in range(0, n - n // 10, n // 10)) > -75]
        if jan:
            am[k] = min(jan, key=rms_db)
    base = min(am.values(), key=rms_db)
    fala_db = rms_db(np.concatenate([arq[t["fala"]][int(t["in"] * SR):int(t["out"] * SR)] for t in tr]))
    snr = fala_db - np.median([rms_db(a) for a in am.values()])
    prop = round(min(0.75, max(0.3, 1 - 10 ** (-(52 - snr) / 20))), 2)
    print("ruído por arquivo", {k: round(float(rms_db(a)), 1) for k, a in am.items()}, "fala", round(float(fala_db), 1))
    lim = {k: sosfiltfilt(butter(2, 70, "high", fs=SR, output="sos"), nr.reduce_noise(y=x, sr=SR, y_noise=am.get(k, base), stationary=True, prop_decrease=prop, n_fft=2048))
           for k, x in arq.items()}
    fd = int(0.012 * SR); ped = []
    for t in tr:
        a = round(t["in"] * SR); s = lim[t["fala"]][a:a + t["n"] * SR // FPS].copy()
        s[:fd] *= np.linspace(0, 1, fd); s[-fd:] *= np.linspace(1, 0, fd); ped.append(s)
    voz, rel = nivelar_frases(np.concatenate(ped), pal)
    voz *= 10 ** ((-16 - medidor().integrated_loudness(voz)) / 20)
    total = q + round(cen["cauda"] * FPS)
    mix = np.zeros(total * SR // FPS); mix[:len(voz)] = voz
    ref = nivel_evento(voz)

    def som(arq, t, rel_db, pico):
        e, sr = sf.read(arq); e = e.mean(axis=1) if e.ndim > 1 else e
        if sr != SR:
            e = resample_poly(e, SR, sr)
        e = e * 10 ** ((ref + rel_db - nivel_evento(e)) / 20)
        i = int((t - pico) * SR); k = max(0, -i); i = max(0, i); e = e[k:][:len(mix) - i]
        mix[i:i + len(e)] += e
    cs = cenas()
    som(os.path.join(REPO, "design-system/sons/externos/keen.wav"), cs[0]["b"] / FPS, -6, 0.96)
    som(os.path.join(REPO, "design-system/sons/PD_clack_v1.wav"), resolver(cen["cta"]["em"], pal) - 0.05 + 0.28, -6, 0)
    m0, m1 = os.path.join(TMP, "mix.wav"), os.path.join(TMP, "master.wav")
    sf.write(m0, mix.astype(np.float32), SR, subtype="FLOAT")
    g = -14 - medir(m0)[0]
    for _ in range(3):
        sh(["ffmpeg", "-v", "error", "-y", "-i", m0, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=1:release=60:level=false,aresample=48000",
            "-ac", "2", "-c:a", "pcm_f32le", m1])
        i, tp = medir(m1); g += -14 - i
    r = {"fala_acima_do_ruido_db": round(float(snr), 1), "reducao_ruido": prop, "master_lufs": i, "pico_dbtp": tp, "frases": rel}
    json.dump(r, open(os.path.join(AQUI, "voz_medicao.json"), "w"), ensure_ascii=False, indent=1)
    print({k: v for k, v in r.items() if k != "frases"}, "ganhos por frase", [f["ganho_db"] for f in rel])


def medir(arq):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])


def textos():
    sh(["npx", "remotion", "render", "src/index.ts", "Natal", os.path.join(TMP, "textos.mov"), f"--props={TMP}/props.json", "--concurrency=4", "--codec=prores",
        "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png", "--muted", "--log=error"], cwd=RM)


def ler_planos(arq, ini, n, w, h, fmt="yuv420p10le", vf=""):
    """n quadros a 30 qps a partir de ini, já girados: planos Y, U e V de 10 bits (ou só luma de 8 bits, para medir)."""
    gray = fmt == "gray"
    d = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{ini:.4f}", "-i", arq, "-an", "-vf", f"fps={FPS},{vf}format={fmt}", "-frames:v", str(n),
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    y, c = w * h, w * h // 4
    for k in range(n):
        if gray:
            b = np.frombuffer(d.stdout.read(y), np.uint8); assert len(b) == y, f"faltou quadro {k}/{n} em {arq}"
            yield b.reshape(h, w)
            continue
        b = np.frombuffer(d.stdout.read((y + 2 * c) * 2), np.uint16)
        assert len(b) == y + 2 * c, f"faltou quadro {k}/{n} em {arq}"
        yield b[:y].reshape(h, w), b[y:y + c].reshape(h // 2, w // 2), b[y + c:].reshape(h // 2, w // 2)
    d.stdout.close(); d.wait()


def estabilizado(c):
    """Clipe 4K (2160×3840): mede o tremor (translação e giro), suaviza a trajetória e recorta com a folga z nos planos de 10 bits."""
    n = c["b"] - c["a"]; arq = os.path.join(FONTE, "clipes", c["arquivo"]); z = c.get("z", 1.08); fy = c.get("fy", 0.5)
    red = list(ler_planos(arq, c["ini"], n, 540, 960, "gray", "scale=540:960:flags=area,"))
    tj = np.zeros((n, 3))
    for k in range(1, n):
        tj[k] = tj[k - 1]
        p0 = cv2.goodFeaturesToTrack(red[k - 1], 400, 0.01, 12)
        if p0 is None:
            continue
        p1, ok, _ = cv2.calcOpticalFlowPyrLK(red[k - 1], red[k], p0, None)
        M, _ = cv2.estimateAffinePartial2D(p0[ok == 1], p1[ok == 1])
        if M is not None:
            tj[k] = tj[k - 1] + [M[0, 2] + (M[0, 0] - 1) * 270 + M[0, 1] * 480, M[1, 2] + M[1, 0] * 270 + (M[1, 1] - 1) * 480, np.arctan2(M[1, 0], M[0, 0])]
    s = 12; r = 3 * s; ker = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); ker /= ker.sum()
    pad = lambda v: np.concatenate([2 * v[0] - np.interp(np.arange(r, 0, -1), np.arange(n), v), v, 2 * v[-1] - np.interp(n - 1 - np.arange(1, r + 1), np.arange(n), v)])
    suav = np.stack([np.convolve(pad(tj[:, i]), ker, "valid") for i in range(3)], 1)
    d = tj - suav
    # folga disponível em x e em y (o foco vertical fora do centro diminui a de y); o giro gasta parte dela
    fx, fyy = 540 * (0.5 - 0.5 / z), 960 * (min(fy, 1 - fy) - 0.5 / z)
    lim = np.array([fx * 0.9, max(0, fyy) * 0.9, 0.012]); usado = float((np.abs(d) / np.maximum(lim, 1e-6)).max()); d = np.clip(d, -lim, lim)
    dif = lambda v: float(np.abs(np.diff(v[:, :2], 2, axis=0)).mean() * 2) if n > 3 else 0
    print(f"{c['id']:20} tremor {dif(tj):.2f} -> {dif(tj - d):.2f} px por quadro (tela 1080); folga usada {usado:.0%}", flush=True)
    for k, pl in enumerate(ler_planos(arq, c["ini"], n, 2160, 3840)):
        out = []
        for P, f in zip(pl, (1, 2, 2)):
            e = 2 / z; co, si = np.cos(d[k, 2]), np.sin(d[k, 2]); w, h = W // f, H // f
            R = np.array([[co, -si], [si, co]]) * e
            t = np.array([2160 / f / 2, 3840 / f * fy]) + d[k, :2] * 4 / f - R @ np.array([w / 2, h / 2])
            out.append(cv2.warpAffine(cv2.blur(P, (2, 2)), np.column_stack([R, t]), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT))
        yield out


def foto(c):
    """Foto do iPhone (Display P3, SDR) no HLG pelo BT.2408, recortada em 9:16 com aproximação lenta e constante."""
    from PIL import Image, ImageOps
    im = np.asarray(ImageOps.exif_transpose(Image.open(os.path.join(FONTE, "fotos", c["foto"]))).convert("RGB")); h0, w0 = im.shape[:2]
    b = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w0}x{h0}", "-i", "-", "-vf",
                        "format=gbrp16le,zscale=tin=iec61966-2-1:pin=smpte432:min=gbr:rin=pc:t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl=203,format=yuv444p10le",
                        "-f", "rawvideo", "-"], input=im.tobytes(), capture_output=True, check=True).stdout
    P = np.frombuffer(b, np.uint16).reshape(3, h0, w0).astype(np.float32); n = c["b"] - c["a"]
    for k in range(n):
        z = c["z0"] + (c["z1"] - c["z0"]) * k / max(1, n - 1); e = min(w0 / W, h0 / H) / z; out = []
        for p, f in zip(P, (1, 2, 2)):
            w, h = W // f, H // f
            M = np.array([[e * f, 0, w0 * c.get("fx", 0.5) - e * f * w / 2], [0, e * f, h0 * c.get("fy", 0.5) - e * f * h / 2]])
            q = cv2.warpAffine(p if f == 1 else cv2.blur(p, (2, 2)), M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
            out.append(np.clip(np.rint(q), 0, 1023).astype(np.uint16))
        yield out


def _cena(c):
    cv2.setNumThreads(1); dest = os.path.join(TMP, "cenas", c["id"] + ".mkv"); os.makedirs(os.path.dirname(dest), exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS), *TAGS, "-i", "-",
                            "-c:v", "ffv1", "-level", "3", "-g", "1", *TAGS, dest], stdin=subprocess.PIPE)
    for pl in (foto if "foto" in c else estabilizado)(c):
        enc.stdin.write(b"".join(np.ascontiguousarray(a).astype(np.uint16).tobytes() for a in pl))
    enc.stdin.close(); assert enc.wait() == 0
    return c["id"]


def cenas_video(so=None):
    """Cada cena vira um arquivo sem perda (FFV1 10 bits), 4 por vez. SO=01,07 refaz só essas."""
    from concurrent.futures import ProcessPoolExecutor
    so = [x for x in os.environ.get("SO", "").split(",") if x]
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(_cena, [c for c in cenas() if not so or c["id"][:2] in so]))


def video():
    cs = cenas(); _, pal, q = linha(); total = q + round(cen["cauda"] * FPS)
    assert cs[0]["a"] == 0 and cs[-1]["b"] == total and all(a["b"] == b["a"] for a, b in zip(cs, cs[1:])), "buraco entre cenas"
    lista = os.path.join(TMP, "lista.txt"); open(lista, "w").write("".join(f"file 'cenas/{c['id']}.mkv'\n" for c in cs))
    # legenda e gancho com o branco a 100% do sinal HLG (Paris REV2: a 75% saía cinza); a placa do DS fica no BT.2408
    forte = SDR_PARA_HLG.replace("npl=203", "npl=1000") + ",format=yuva444p10le"; normal = SDR_PARA_HLG + ",format=yuva444p10le"
    ov = "overlay=format=yuv444p10:alpha=straight:eof_action=pass"; tc = f"{resolver(cen['cta']['em'], pal) - 0.06:.3f}"
    fc = (f"[1:v]split=3[a][b][c];[a]{forte}[a1];[b]crop=1080:1000:0:0,{normal}[b1];[c]crop=1080:920:0:1000,{forte}[c1];"
          f"[0:v][a1]{ov}:enable='lt(t,{tc})'[x];[x][b1]{ov}:enable='gte(t,{tc})'[y];[y][c1]{ov}:y=1000:enable='gte(t,{tc})',format=yuv420p10le[v]")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", lista, "-i", f"{TMP}/textos.mov", "-i", f"{TMP}/master.wav", "-filter_complex", fc,
        "-map", "[v]", "-map", "2:a", "-r", str(FPS), "-c:v", "libx265", "-preset", "fast", "-crf", "14", "-profile:v", "main10", "-x265-params",
        "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error", *TAGS, "-tag:v", "hvc1",
        "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", f"{AQUI}/{NOME}.mp4"])


VER = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"  # só para olhar


def previa():
    v = f"{AQUI}/{NOME}.mp4"; cs = cenas()
    a = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps=1,scale=216:384,{VER},tile=10x6", "-frames:v", "1", f"{AQUI}/qa_frames/folha_1s.jpg"])
    sel = "+".join(f"eq(n,{(c['a'] + c['b']) // 2})" for c in cs)
    sh(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"select='{sel}',scale=270:480,{VER},tile=7x4", "-frames:v", "1", "-fps_mode", "vfr", f"{AQUI}/qa_frames/cenas.jpg"]); a.wait()


def conferir():
    """Cor: cena (antes do texto) × clipe original, média dos planos no recorte sem estabilizar; e o arquivo final."""
    v = f"{AQUI}/{NOME}.mp4"; pior = (0, "")
    for c in cenas():
        k = (c["b"] - c["a"]) // 2
        a = next(ler_planos(os.path.join(TMP, "cenas", c["id"] + ".mkv"), max(0, k - .5) / FPS, 1, W, H)); b = next(ler_planos(v, (c["a"] + k - .5) / FPS, 1, W, H))  # meio quadro antes: o mesmo quadro nos dois
        # faixa sem texto: abaixo da legenda e da sombra (y > 1500)
        pior = max(pior, (max(abs(float(x[1500 // f:].mean()) - float(y[1500 // f:].mean())) for x, y, f in zip(a, b, (1, 2, 2))), c["id"]))
    print(f"cor: maior diferença cena × final {pior[0]:.2f}/1023 em {pior[1]} · áudio (LUFS, dBTP) {medir(v)}")
    sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,codec_tag_string,width,height,pix_fmt,color_transfer,nb_frames:format=duration,size", "-of", "compact", v])


if __name__ == "__main__":
    for passo in sys.argv[1:]:
        globals()[passo]()
