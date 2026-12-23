"""Reel "Não confie em uma conexão curta na Europa" · REV1. Roda de dentro de reels/ees-fila/rev1:
  python3 scripts/alinhar.py            tempo de cada palavra
  python3 scripts/reel.py props|audio|textos|video|previa|conferir
Voz, nivelamento e legenda: mesmas funções do Reel de Amsterdam (preparar.py, branch claude/charming-fermat-fc68co).
Cor: HLG 10 bits do iPhone sem conversão (Diego, 19/12/2026, Reel da Bélgica); recorte e estabilização nos planos Y/U/V.
Textos SDR entram no HLG pelo BT.2408 (npl 203). O Claude não escuta áudio: a escuta é do Diego."""
import json, os, re, subprocess, sys
import cv2
import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(AQUI, "_tmp"); os.makedirs(TMP, exist_ok=True)
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
RM = os.path.join(REPO, "design-system", "remotion")
NOME = "reel_ees-fila_rev1"
SR, FPS, W, H, LARGURA_MAX = 48000, 30, 1080, 1920, 800
ler = lambda n: json.load(open(os.path.join(AQUI, n), encoding="utf-8"))
ed, cen = ler("edicao.json"), ler("cenas.json")
FALA = os.path.normpath(os.path.join(AQUI, ed["fonte"]))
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
        if re.search(r"[.?!,]$", w["texto"]) or w is palavras[-1]:
            frases.append(atual)
            atual = []
    # frase de uma palavra só ("Primeiro,") anda com a seguinte do mesmo trecho: nada de palavra solta na tela
    k = 0
    while k < len(frases) - 1:
        if len(frases[k]) == 1 and frases[k][0]["fala"] == frases[k + 1][0]["fala"]:
            frases[k:k + 2] = [frases[k] + frases[k + 1]]
        elif len(frases[k + 1]) == 1 and frases[k][0]["fala"] == frases[k + 1][0]["fala"]:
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
                txt = re.sub(r"[,.]", "", " ".join(trocar(troca, x) for x in g))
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
        ps = [{"texto": re.sub(r"[,.]$", "", trocar(troca, x)), "ini": x["ini"], "fim": x["fim"]} for x in g]
        out.append({"palavras": ps, "ini": round(ini, 3), "fim": round(fim, 3)})
    return out


def linha():
    """Trechos em quadros inteiros e palavras no tempo do Reel."""
    al = ler("transcricao_alinhada.json")
    tr, pal, q = [], [], 0
    for f in ed["falas"]:
        n = round((f["out"] - f["in"]) * FPS)
        tr.append({"fala": f["id"], "in": f["in"], "q": q, "n": n})
        for w in al[f["id"]]:
            pal.append({"fala": f["id"], "texto": w["texto"], "ini": round(q / FPS + w["ini"] - f["in"], 3), "fim": round(q / FPS + w["fim"] - f["in"], 3)})
        q += n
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
    leg = grupos_legenda([w for w in pal if w["fala"] != "f1"], {}, cen["quebrar_antes"])
    p = {"quadros": total, "gancho": linhas, "ganchoTopo": g["topo"], "fimGancho": fim_g, "legendas": leg, "cta": dict(cen["cta"], ini_q=cs[-1]["a"])}
    json.dump(p, open(os.path.join(TMP, "props.json"), "w"), ensure_ascii=False)
    for c in cs:
        print(f"{c['id']:12} {c['a'] / FPS:6.2f}-{c['b'] / FPS:6.2f}  {(c['b'] - c['a']) / FPS:.2f} s")
    print(f"total {total / FPS:.2f} s;", " | ".join(" ".join(w["texto"] for w in x["palavras"]) for x in leg))
    print("maior legenda", max(fonte(66, "inter/files/inter-latin-800-normal").getlength(" ".join(w["texto"] for w in x["palavras"])) for x in leg), "px")


def audio():
    import noisereduce as nr
    from scipy.signal import butter, sosfiltfilt, resample_poly
    tr, pal, q = linha()
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", FALA, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
    n = int(0.4 * SR)
    # perfil de ruído: o trecho mais quieto fora das falas usadas
    livres = [i for i in range(SR, len(x) - n, n // 4) if not any(i / SR < f["out"] and (i + n) / SR > f["in"] for f in ed["falas"])]
    am = min((x[i:i + n] for i in livres), key=rms_db)
    fala_db = rms_db(np.concatenate([x[int(f["in"] * SR):int(f["out"] * SR)] for f in ed["falas"]]))
    snr = fala_db - rms_db(am)
    prop = round(min(0.85, max(0.3, 1 - 10 ** (-(52 - snr) / 20))), 2)
    y = nr.reduce_noise(y=x, sr=SR, y_noise=am, stationary=True, prop_decrease=prop, n_fft=2048)
    y = sosfiltfilt(butter(2, 70, "high", fs=SR, output="sos"), y)
    fd = int(0.012 * SR); ped = []
    for t in tr:
        a = round(t["in"] * SR); s = y[a:a + t["n"] * SR // FPS].copy()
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
    som(os.path.join(REPO, "design-system/sons/PD_clack_v1.wav"), cs[-1]["a"] / FPS + 0.28, -6, 0)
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
    sh(["npx", "remotion", "render", "src/index.ts", "Ees", os.path.join(TMP, "textos.mov"), f"--props={TMP}/props.json", "--concurrency=4", "--codec=prores",
        "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png", "--muted", "--log=error"], cwd=RM)


def ler_planos(arq, ini, n, w, h):
    d = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ini:.4f}", "-i", arq, "-an", "-vf", f"fps={FPS},format=yuv420p10le", "-frames:v", str(n),
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    y, c = w * h, w * h // 4
    for k in range(n):
        b = np.frombuffer(d.stdout.read((y + 2 * c) * 2), np.uint16)
        assert len(b) == y + 2 * c, f"faltou quadro {k}/{n} em {arq}"
        yield b[:y].reshape(h, w), b[y:y + c].reshape(h // 2, w // 2), b[y + c:].reshape(h // 2, w // 2)
    d.stdout.close(); d.wait()


def estabilizado(c):
    """Clipe 4K (2160×3840): mede o tremor (translação e giro), suaviza a trajetória e recorta 5% nos planos de 10 bits."""
    n = c["b"] - c["a"]; arq = os.path.normpath(os.path.join(AQUI, "../fonte/extras", c["arquivo"]))
    q = list(ler_planos(arq, c["ini"], n, 2160, 3840))
    red = [cv2.resize((a >> 2).astype(np.uint8), (540, 960), interpolation=cv2.INTER_AREA) for a, _, _ in q]
    tj = np.zeros((n, 3))
    for k in range(1, n):
        p0 = cv2.goodFeaturesToTrack(red[k - 1], 400, 0.01, 12)
        p1, ok, _ = cv2.calcOpticalFlowPyrLK(red[k - 1], red[k], p0, None)
        M, _ = cv2.estimateAffinePartial2D(p0[ok == 1], p1[ok == 1])
        tj[k] = tj[k - 1] + [M[0, 2] + (M[0, 0] - 1) * 270 + M[0, 1] * 480, M[1, 2] + M[1, 0] * 270 + (M[1, 1] - 1) * 480, np.arctan2(M[1, 0], M[0, 0])]
    s = 12; r = 3 * s; ker = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); ker /= ker.sum()
    # extrapola as pontas por reflexão ímpar, para não puxar a câmera no começo e no fim
    suav = np.stack([np.convolve(np.pad(tj[:, i], r, mode="reflect", reflect_type="odd"), ker, "valid") for i in range(3)], 1)
    d = tj - suav
    lim = np.array([540 * 0.022, 960 * 0.022, 0.008]); d = np.clip(d, -lim, lim)
    dif = lambda v: float(np.abs(np.diff(v[:, :2], 2, axis=0)).mean() * 2)
    print(f"{c['id']:12} tremor {dif(tj):.2f} -> {dif(tj - d):.2f} px (tela 1080)")
    z = c.get("zoom", 1.06); fy = c.get("foco_y", 0.5)
    for k, pl in enumerate(q):
        out = []
        for P, f in zip(pl, (1, 2, 2)):
            e = 2 / z; co, si = np.cos(d[k, 2]), np.sin(d[k, 2]); w, h = W // f, H // f
            R = np.array([[co, -si], [si, co]]) * e
            t = np.array([2160 / f / 2, 3840 / f * fy]) + d[k, :2] * 4 / f - R @ np.array([w / 2, h / 2])
            # reduz com área antes de amostrar: sem serrilhado na fila
            out.append(cv2.warpAffine(cv2.blur(P, (2, 2)), np.column_stack([R, t]), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT))
        yield out


def video():
    tr, _, q = linha(); total = q + round(cen["cauda"] * FPS); cs = cenas()
    # legenda e gancho com o branco a 100% do sinal HLG (Paris REV2: a 75% saía cinza); a placa do DS fica no BT.2408
    forte = SDR_PARA_HLG.replace("npl=203", "npl=1000") + ",format=yuva444p10le"; normal = SDR_PARA_HLG + ",format=yuva444p10le"
    ov = "overlay=format=yuv444p10:alpha=straight:eof_action=pass"; tc = f"{cs[-1]['a'] / FPS - 0.001:.3f}"
    fc = (f"[1:v]split=3[a][b][c];[a]{forte}[a1];[b]crop=1080:1000:0:0,{normal}[b1];[c]crop=1080:920:0:1000,{forte}[c1];"
          f"[0:v][a1]{ov}:enable='lt(t,{tc})'[x];[x][b1]{ov}:enable='gte(t,{tc})'[y];[y][c1]{ov}:y=1000:enable='gte(t,{tc})',format=yuv420p10le[v]")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS), *TAGS, "-i", "-",
                            "-i", f"{TMP}/textos.mov", "-i", f"{TMP}/master.wav", "-filter_complex",
                            fc,
                            "-map", "[v]", "-map", "2:a", "-c:v", "libx265", "-preset", "fast", "-crf", "13", "-profile:v", "main10", "-x265-params",
                            "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error", *TAGS, "-tag:v", "hvc1",
                            "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", f"{AQUI}/{NOME}.mp4"], stdin=subprocess.PIPE)
    atual = None
    for t in tr + [{"in": None, "q": q, "n": total - q}]:
        gf = ler_planos(FALA, t["in"], t["n"], W, H) if t["in"] is not None else None
        for k in range(t["n"]):
            fq = t["q"] + k; c = next((c for c in cs if c["a"] <= fq < c["b"]), None)
            pl = next(gf) if gf else None
            if c:
                if not atual or atual[0] != c["id"]:
                    atual = (c["id"], estabilizado(c))
                pl = next(atual[1])
            enc.stdin.write(b"".join(np.ascontiguousarray(a).astype(np.uint16).tobytes() for a in pl))
    enc.stdin.close(); assert enc.wait() == 0


VER = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"  # só para olhar


def previa():
    v = f"{AQUI}/{NOME}.mp4"
    a = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps=1,scale=216:384,{VER},tile=10x5", "-frames:v", "1", f"{AQUI}/qa_frames/folha_1s.jpg"])
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "2.4", "-i", v, "-vf", VER, "-frames:v", "1", "-q:v", "2", f"{AQUI}/capa_ees-fila_rev1.jpg"]); a.wait()


def conferir():
    """Cor da gravação: fonte × final, média dos planos numa faixa sem texto; e o áudio do arquivo final."""
    v = f"{AQUI}/{NOME}.mp4"; tr, _, _ = linha(); cs = cenas(); pior = 0
    for t in tr:
        k = next((k for k in range(5, t["n"]) if not any(c["a"] <= t["q"] + k < c["b"] for c in cs)), None)
        if k is None:
            continue
        a = next(ler_planos(FALA, t["in"] + k / FPS, 1, W, H)); b = next(ler_planos(v, (t["q"] + k) / FPS, 1, W, H))
        pior = max([pior] + [abs(float(x[: 1100 // f].mean()) - float(y[: 1100 // f].mean())) for x, y, f in zip(a, b, (1, 2, 2))])
    print(f"cor: maior diferença fonte × final {pior:.2f}/1023 · áudio {medir(v)}")
    sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,codec_tag_string,width,height,pix_fmt,color_transfer,nb_frames:format=duration,size", "-of", "compact", v])


if __name__ == "__main__":
    for passo in sys.argv[1:]:
        globals()[passo]()
