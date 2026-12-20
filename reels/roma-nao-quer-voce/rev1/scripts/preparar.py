"""Reel "Roma não quer você lá" · REV1 · preparação para o Remotion (copiado do preparar.py do Reel de Florença, REV1).

Lê edicao.json, transcricao_alinhada.json e cenas.json e gera, em _tmp/public/ (fora do git):
  voz.wav      voz do Diego: 13 trechos da gravação do quarto (um por take, na ordem dele), cortados no início e no fim
               exatos da fala, sem acelerar
  fala.mp4     vídeo do Diego cortado nos MESMOS trechos da voz (boca em sincronia)
  broll/*.mp4  planos do acervo de Roma (mudos, recortados para a camada, estabilizados quando pedido)
  img/*        print do Turismo Roma, fotos (do Diego e CC0) e quadros do acervo (fundos das animações)
  sfx.wav      efeitos de transição (kit PDX_*, volumes da REFERENCIA_EDICAO_FORMATOS 4.1); sem o "keen" e sem música
  props.json   cenas em quadros, legendas palavra a palavra, gancho, palavras-chave e CTA
Cor: nenhuma edição (pedido do Diego, 20/12/2026: o vídeo dele já vem editado). Só a conversão técnica HLG → SDR aprovada
(CLAUDE.md, 12: Reinhard, npl 203) nos arquivos HLG do iPhone; o que já é SDR entra como está.
Roda de dentro de reels/roma-nao-quer-voce/rev1:  python3 scripts/preparar.py
O Claude não escuta áudio: tudo aqui é medido; a escuta é do Diego.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess

import numpy as np
import soundfile as sf

SR = 48000
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(AQUI, "_tmp")
PUB = os.path.join(TMP, "public")
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))

ed = json.load(open(os.path.join(AQUI, "edicao.json"), encoding="utf-8"))
alin = json.load(open(os.path.join(AQUI, "transcricao_alinhada.json"), encoding="utf-8"))
cen = json.load(open(os.path.join(AQUI, "cenas.json"), encoding="utf-8"))
FPS = ed["fps"]
MIN_CENA = {"broll": 2.0, "fala": 2.0, "foto": 1.0, "anim": 0.9}  # s: nada gravado pelo Diego (acervo ou rosto) abaixo de 2 s
SAIDA_Q = {"whip": 8, "dissolve": 12, "zoom": 12}  # quadros que a cena que sai continua na tela durante a transição
FONTE = os.path.normpath(os.path.join(AQUI, ed["fonte_dir"]))
ACERVO = os.path.normpath(os.path.join(AQUI, cen["acervo_dir"]))

# HLG (iPhone) → SDR BT.709: a conversão aprovada pelo Diego em 19/11/2026 (CLAUDE.md, 12). Não é ajuste de cor.
TONEMAP = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
X264 = ["-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


def sh(cmd):
    subprocess.run(cmd, check=True)


def carregar(arq):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def nivel_evento(x):
    """Nível de um som curto: RMS dos 100 ms mais fortes (mesma medida para voz e efeitos)."""
    n = int(0.1 * SR)
    if len(x) <= n:
        return rms_db(x)
    return float(max(rms_db(x[i:i + n]) for i in range(0, len(x) - n, n // 4)))


def hlg(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", arq],
                       capture_output=True, text=True)
    return r.stdout.strip().strip(",") in ("arib-std-b67", "smpte2084")


# ---------------------------------------------------------------- voz e vídeo do Diego
RUIDO_ALVO = 52  # dB abaixo do loudness da fala


def piso_ruido(x):
    n = int(0.05 * SR)
    v = np.array([rms_db(x[i:i + n]) for i in range(0, len(x) - n, n)])
    return float(np.percentile(v[v > -100], 5))


def medir_lufs(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def lufs_de(x):
    arq = os.path.join(TMP, "_medir.wav")
    sf.write(arq, x.astype(np.float32), SR)
    return medir_lufs(arq)


def filtrar(x, filtros):
    ent, sai = os.path.join(TMP, "_ent.wav"), os.path.join(TMP, "_sai.wav")
    sf.write(ent, x.astype(np.float32), SR)
    sh(["ffmpeg", "-v", "error", "-y", "-i", ent, "-af", filtros, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le", sai])
    y, _ = sf.read(sai)
    return y[:len(x)] if len(y) >= len(x) else np.concatenate([y, np.zeros(len(x) - len(y))])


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


def voz_e_fala():
    """Uma gravação contínua (o quarto), 13 trechos na ordem do Diego: redução de ruído leve uma vez no arquivo inteiro
    (perfil do trecho mais quieto), passa-alta, corte no silêncio (quadros inteiros, fade de 12 ms), cada frase no mesmo
    loudness, compressor suave 2:1 e ganho até −16 LUFS (o master leva a −14)."""
    os.makedirs(PUB, exist_ok=True)
    chave = hashlib.md5(json.dumps([ed, alin], sort_keys=True).encode()).hexdigest()
    cache = os.path.join(TMP, "voz.json")
    if os.path.exists(cache) and os.path.exists(os.path.join(PUB, "fala.mp4")) and os.path.exists(os.path.join(PUB, "voz.wav")):
        vj = json.load(open(cache, encoding="utf-8"))
        if vj.get("chave") == chave:
            print("voz: reaproveitada do cache")
            return vj["trechos"], vj["palavras"]
    import noisereduce as nrd
    fade = int(ed["audio"]["fade_ms"] / 1000 * SR)
    arq = os.path.join(FONTE, ed["fontes"]["Q"])
    x = carregar(arq)
    todas = [(w["ini"], w["fim"]) for f in ed["falas"] for w in alin[f["id"]]]
    n = int(0.4 * SR)
    cand = [i for i in range(int(0.05 * SR), len(x) - n, int(0.05 * SR))
            if not any(i / SR - 0.15 < b and (i + n) / SR + 0.15 > a for a, b in todas)]
    amostra = min((x[i:i + n] for i in cand), key=rms_db)
    fala_lufs = lufs_de(np.concatenate([x[int(a * SR):int(b * SR)] for a, b in todas]))
    abaixo = fala_lufs - rms_db(amostra)
    prop = round(min(0.92, max(0.4, 1 - 10 ** (-(RUIDO_ALVO - abaixo) / 20))), 2)
    y = nrd.reduce_noise(y=x, sr=SR, y_noise=amostra, stationary=True, prop_decrease=prop, n_fft=2048)
    y = filtrar(y, f"highpass=f={ed['audio']['passa_alta_hz']}")
    relatorio = {"fonte": ed["fontes"]["Q"], "lufs_fala_bruta": round(fala_lufs, 1), "ruido_abaixo_da_fala_db_antes": round(abaixo, 1),
                 "reducao_ruido": prop, "piso_bruto_db": round(piso_ruido(x), 1)}
    pedacos, trechos, palavras, t = [], [], [], 0.0
    for fa in ed["falas"]:
        a = fa["in"]
        nq = round((fa["out"] - fa["in"]) * FPS)
        m = int(round(nq / FPS * SR))
        seg = y[int(round(a * SR)):int(round(a * SR)) + m].copy()
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        # pausa depois do trecho (pedido do Diego, 02/12/2026: tempo para a pessoa tirar o print do mapa): som ambiente do
        # quarto, tirado de um trecho sem fala da própria gravação (edicao.json, audio.tom_quarto); a imagem fica parada
        pq = round(fa.get("pausa_depois", 0) * FPS)
        if pq:
            t0, t1 = ed["audio"]["tom_quarto"]
            tom = y[int(t0 * SR):int(t1 * SR)].copy()
            mp = int(round(pq / FPS * SR))
            tom = np.tile(tom, mp // len(tom) + 1)[:mp]
            tom[:fade] *= np.linspace(0, 1, fade)
            tom[-fade:] *= np.linspace(1, 0, fade)
            seg = np.concatenate([seg, tom])
        pedacos.append(seg)
        trechos.append({"fala": fa["id"], "in": a, "out": round(a + nq / FPS, 4), "inicio": round(t, 4), "quadros": nq + pq, "pausa_q": pq,
                        "pb": bool(fa.get("pb"))})
        for w in alin[fa["id"]]:
            palavras.append({"fala": fa["id"], "texto": w["texto"], "ini": round(t + w["ini"] - a, 3), "fim": round(t + w["fim"] - a, 3), "prob": w["prob"]})
        t += (nq + pq) / FPS
    voz = np.concatenate(pedacos)
    voz, frases_rel = nivelar_frases(voz, palavras)
    sf.write(os.path.join(TMP, "voz_igualada.wav"), voz.astype(np.float32), SR)
    sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(TMP, "voz_igualada.wav"), "-af",
        "acompressor=threshold=-26dB:ratio=2:attack=8:release=160:makeup=1:knee=4", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le",
        os.path.join(TMP, "voz_tratada.wav")])
    v, _ = sf.read(os.path.join(TMP, "voz_tratada.wav"))
    v = v[:len(voz)]
    lufs = medir_lufs(os.path.join(TMP, "voz_tratada.wav"))
    v = v * 10 ** ((-16 - lufs) / 20)
    sf.write(os.path.join(PUB, "voz.wav"), v.astype(np.float32), SR)
    mtr = medidor()
    for f in frases_rel:
        f["depois_lufs"] = round(lufs_trecho(mtr, v, f["ini"], f["fim"]), 1)
    ds = np.array([f["depois_lufs"] for f in frases_rel])
    an = np.array([f["antes_lufs"] for f in frases_rel])
    resumo = {"frases": len(frases_rel), "antes": {"min": float(an.min()), "max": float(an.max()), "desvio": round(float(an.std()), 2)},
              "depois": {"min": float(ds.min()), "max": float(ds.max()), "desvio": round(float(ds.std()), 2)}}
    relatorio["piso_final_db"] = round(piso_ruido(v), 1)
    print("frases: antes", resumo["antes"], "· depois", resumo["depois"], "· ruído", relatorio)
    json.dump({"gravacao": relatorio, "frases": frases_rel, "resumo_frases": resumo},
              open(os.path.join(AQUI, "voz_medicao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # vídeo do Diego: mesmos trechos, 1080 × 1920, 30 qps; só a conversão HLG → SDR e o corte (nenhum filtro)
    partes = []
    conv = TONEMAP + "," if hlg(arq) else ""
    for i, tr in enumerate(trechos):
        p = os.path.join(TMP, f"fala_{i}_{tr['in']:.3f}_{tr['quadros']}.mp4")
        if not os.path.exists(p):
            pausa = f",tpad=stop_mode=clone:stop={tr['pausa_q']}" if tr.get("pausa_q") else ""  # pausa: último quadro parado
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{tr['in']:.4f}", "-i", arq, "-vf",
                f"{conv}scale=1080:1920:flags=lanczos,fps={FPS},trim=end_frame={tr['quadros'] - tr.get('pausa_q', 0)}{pausa}",
                "-frames:v", str(tr["quadros"]), "-an", *X264, p])
        partes.append(p)
    lst = os.path.join(TMP, "fala.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in partes))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(PUB, "fala.mp4")])
    json.dump({"chave": chave, "trechos": trechos, "palavras": palavras}, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return trechos, palavras


# ---------------------------------------------------------------- âncoras
INICIOS = {}


def limpa(s):
    return re.sub(r"[^\wÀ-ÿ]", "", s.lower())


def resolver(anc, palavras):
    """'f2:menos', 'f6:de#2', 'f3:mais-0.05', 'f2:^' (início do trecho), número em s. Devolve segundos no tempo do Reel."""
    if isinstance(anc, (int, float)):
        return float(anc)
    m = re.match(r"^(f\d+[a-z]?):([^#+\-]+)(?:#(\d+))?([+\-][\d.]+)?$", anc)
    if not m:
        raise ValueError(anc)
    fala, pal, n, desl = m.group(1), m.group(2), int(m.group(3) or 1), float(m.group(4) or 0)
    if pal == "^":
        return INICIOS[fala] + desl
    if pal == "$":  # 'f4:$' = fim do trecho da fala 4 no Reel
        return INICIOS[fala + "$"] + desl
    achadas = [w for w in palavras if w["fala"] == fala and limpa(w["texto"]) == limpa(pal)]
    if len(achadas) < n:
        raise ValueError(f"âncora não achada: {anc}")
    return achadas[n - 1]["ini"] + desl


# ---------------------------------------------------------------- planos do acervo
def broll(c, ini_q, fim_q):
    """Recorta o trecho do plano na proporção da camada (tela dividida 1080×900 ou cheia 1080×1920), com a rotação do
    iPhone aplicada (nos de Florença a etiqueta está certa). Estabiliza (vidstab, 2 passadas) quando 'estabilizar' é pedido: só o tremor da mão (zoom fixo de 5%, deslocamento
    de até 24 px), sem o zoom automático, que reenquadrava as panorâmicas e cortava a cúpula e o Davi na prévia.
    Nunca muda a velocidade."""
    b = dict(cen["broll"][c["arquivo"]])
    ini = c.get("ini_src", b["ini"])
    w, h = (1080, 900) if c["layout"] == "split" else (1080, 1920)
    nq = fim_q - ini_q
    dur = nq / FPS
    if ini + dur > b["fim_limpo"] + 1e-6:
        raise SystemExit(f"plano curto demais: {c['id']} precisa de {dur:.2f} s de {c['arquivo']} desde {ini} (limpo até {b['fim_limpo']})")
    chave = json.dumps(["v2", c["arquivo"], b, ini, {k: c.get(k) for k in ("foco_x", "foco_x_fim", "foco_y", "zoom_src", "layout", "estabilizar")}, nq], sort_keys=True)
    nome = f"broll/{c['id']}_{hashlib.md5(chave.encode()).hexdigest()[:8]}.mp4"
    out = os.path.join(PUB, nome)
    if os.path.exists(out):
        return nome
    src = os.path.join(ACERVO, c["arquivo"])
    fx = c.get("foco_x", b.get("foco_x", 0.5))
    fy = c.get("foco_y", b.get("foco_y", 0.5))
    z = c.get("zoom_src", b.get("zoom_src", 1.0))
    cw = f"min(iw,ih*{w}/{h})/{z}"
    ch = f"min(ih,iw*{h}/{w})/{z}"
    fx1 = c.get("foco_x_fim")
    fxe = f"({fx}+({fx1}-{fx})*(0.5-0.5*cos(PI*min(t/{dur:.3f},1))))" if fx1 is not None else str(fx)
    crop = f"crop=w='{cw}':h='{ch}':x='(iw-{cw})*{fxe}':y='(ih-{ch})*{fy}'"
    conv = TONEMAP + "," if hlg(src) else ""
    base = f"{conv}scale=1080:-2:flags=lanczos"
    estab = c.get("estabilizar", b.get("estabilizar", False))
    if estab:
        trf = os.path.join(TMP, f"{c['id']}.trf")
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-i", src, "-t", f"{dur + 0.5:.3f}",
            "-vf", f"{base},vidstabdetect=shakiness=6:accuracy=15:result={trf}", "-f", "null", "-"])
        base += f",vidstabtransform=input={trf}:smoothing=20:optzoom=0:zoom=5:maxshift=24:maxangle=0.03:crop=black:interpol=bicubic"
    vf = f"{base},{crop},scale={w}:{h}:flags=lanczos,fps={FPS},format=yuv420p"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-i", src, "-vf", vf, "-frames:v", str(nq), "-an", *X264, out])
    return nome


def quadro(nome, q):
    """Quadro parado do acervo (fundo de animação ou foto), com a mesma conversão HLG → SDR; sem filtro de cor."""
    out = os.path.join(PUB, "img", nome)
    if os.path.exists(out):
        return
    src = os.path.join(ACERVO, q["arquivo"])
    conv = TONEMAP + "," if hlg(src) else ""
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{q['t']:.3f}", "-i", src, "-vf", f"{conv}scale=1080:-2:flags=lanczos", "-frames:v", "1", "-q:v", "2", out])


# ---------------------------------------------------------------- legendas
LARGURA_MAX = 800  # px; centrada em x 540, a linha cabe até x 940 (zona segura até 944)
_fonte = None


def largura_legenda(txt):
    """Largura real da legenda (Inter 800, 66 px), pela métrica da fonte usada no render."""
    global _fonte
    if _fonte is None:
        from fontTools.ttLib import TTFont
        from PIL import ImageFont
        ttf = os.path.join(TMP, "inter800.ttf")
        if not os.path.exists(ttf):
            f = TTFont(os.path.join(REPO, "design-system", "remotion", "node_modules", "@fontsource", "inter", "files", "inter-latin-800-normal.woff2"))
            f.flavor = None
            f.save(ttf)
        _fonte = ImageFont.truetype(ttf, 66)
    return _fonte.getlength(txt)


def trocar(troca, w):
    return troca.get(f"{w['fala']}:{limpa(w['texto'])}", troca.get(limpa(w["texto"]), w["texto"]))


FUNCIONAIS = {"de", "da", "do", "das", "dos", "a", "o", "as", "os", "e", "que", "em", "na", "no", "um", "uma", "ao", "pela", "pelo", "com", "para",
              "pra", "se", "me", "é", "seu", "sua", "suas", "nas", "como", "te", "uns"}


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
                if largura_legenda(txt) > LARGURA_MAX:
                    c += 400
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


# ---------------------------------------------------------------- efeitos sonoros
def efeitos(sons, total_q, ref_voz):
    n = int(total_q / FPS * SR) + SR
    mix = np.zeros(n)
    dirx = os.path.join(REPO, "design-system", "sons", "externos")
    usados = []
    for s in sons:
        x, sr = sf.read(os.path.join(dirx, s["arquivo"]))
        if x.ndim > 1:
            x = x.mean(axis=1)
        if sr != SR:
            from math import gcd
            from scipy.signal import resample_poly
            k = gcd(SR, sr)
            x = resample_poly(x, SR // k, sr // k)
        g = ref_voz + s["rel_db"] - nivel_evento(x)
        x = x * 10 ** (g / 20)
        pico = int(np.argmax(np.abs(x))) if s.get("alinhar") == "pico" else 0
        i = max(0, int(s["t"] * SR) - pico)
        mix[i:i + len(x)] += x[:n - i]
        usados.append({**s, "ganho_db": round(g, 1)})
    sf.write(os.path.join(PUB, "sfx.wav"), mix.astype(np.float32), SR)
    return usados


def nivel_evento_voz():
    v, _ = sf.read(os.path.join(PUB, "voz.wav"))
    n = int(0.1 * SR)
    xs = np.array([rms_db(v[i:i + n]) for i in range(0, len(v) - n, n)])
    return float(np.median(xs[xs > np.max(xs) - 25]))


# ---------------------------------------------------------------- montagem
def main():
    os.makedirs(os.path.join(PUB, "broll"), exist_ok=True)
    os.makedirs(os.path.join(PUB, "img"), exist_ok=True)
    trechos, palavras = voz_e_fala()
    INICIOS.update({tr["fala"]: tr["inicio"] for tr in trechos})
    INICIOS.update({tr["fala"] + "$": tr["inicio"] + tr["quadros"] / FPS for tr in trechos})
    voz_q = sum(t["quadros"] for t in trechos)
    quadros = voz_q + round(cen["cta"]["cauda"] * FPS)

    def q(anc):
        return round(resolver(anc, palavras) * FPS) if anc != "fim" else quadros

    def rel(anc, ini_q):
        return round(resolver(anc, palavras) - ini_q / FPS, 3)

    cenas = []
    proxima = {c["id"]: (cen["cenas"][i + 1].get("transicao") if i + 1 < len(cen["cenas"]) else None) for i, c in enumerate(cen["cenas"])}
    for c in cen["cenas"]:
        ini_q, fim_q = q(c["ini"]), q(c["fim"])
        c2 = {k: v for k, v in c.items() if k not in ("ini", "fim", "nota", "ini_src", "estabilizar", "foco_x", "foco_x_fim", "foco_y", "zoom_src")}
        c2.update(ini_q=ini_q, fim_q=fim_q)
        if "marcos" in c:
            c2["marcos"] = {k: rel(v, ini_q) for k, v in c["marcos"].items()}
        saida = proxima[c["id"]] if c["tipo"] != "fala" else None
        extra = SAIDA_Q.get(saida, 0) if saida else 0
        c2["extra_q"] = extra
        c2["saida"] = saida
        if "letreiro" in c:
            c2["letreiro"] = [{**l, "em": rel(l["em"], ini_q)} for l in c["letreiro"]]
        if "carimbos" in c:
            c2["carimbos"] = [{**k, "em": rel(k["em"], ini_q)} for k in c["carimbos"]]
        if "fita" in c:
            c2["fita"] = [{**f, "em": rel(f["em"], ini_q)} for f in c["fita"]]
        if "dados" in c:
            d = json.loads(json.dumps(c["dados"]))
            for ln in d.get("linhas", []):
                ln["em"] = rel(ln["em"], ini_q)
                if "ate" in ln:
                    ln["ate"] = rel(ln["ate"], ini_q)
            for mk in d.get("marcas", []):
                mk["em"] = rel(mk["em"], ini_q)
            c2["dados"] = d
        if c["tipo"] == "broll":
            c2["arquivo"] = broll(c, ini_q, fim_q + extra)
        cenas.append(c2)
    for a, b in zip(cenas, cenas[1:]):
        if a["fim_q"] != b["ini_q"]:
            raise SystemExit(f"buraco/sobreposição entre {a['id']} e {b['id']}: {a['fim_q']} × {b['ini_q']}")
    exc = cen.get("min_excecao", {})
    curtas = [f"{c['id']} ({(c['fim_q'] - c['ini_q']) / FPS:.2f} s)" for c in cenas
              if c["fim_q"] - c["ini_q"] < round(exc.get(c["id"], MIN_CENA[c["tipo"]]) * FPS) - 1e-9]
    if curtas:
        raise SystemExit("cenas curtas demais: " + ", ".join(curtas))
    if cenas[0]["ini_q"] != 0 or cenas[-1]["fim_q"] != quadros:
        raise SystemExit("cenas não cobrem o Reel inteiro")

    imagens = {}
    for k, v in cen["imagens"].items():
        if isinstance(v, str):  # arquivo em imagens/ (print, fotos CC0)
            shutil.copy(os.path.join(AQUI, "imagens", v), os.path.join(PUB, "img", v))
            imagens[k] = {"arquivo": f"img/{v}"}
        elif "foto" in v:  # foto do Diego (JPEG do iPhone, em fonte/acervo): só a orientação do EXIF e a redução; sem filtro
            from PIL import Image, ImageOps
            nome = f"{k}.jpg"
            im = ImageOps.exif_transpose(Image.open(os.path.join(ACERVO, v["foto"]))).convert("RGB")
            im.thumbnail((2160, 2160))
            im.save(os.path.join(PUB, "img", nome), quality=95)
            imagens[k] = {"arquivo": f"img/{nome}"}
        else:  # quadro do acervo
            nome = f"{k}.jpg"
            quadro(nome, v)
            imagens[k] = {"arquivo": f"img/{nome}"}

    gancho = []
    for b in cen["gancho"]["blocos"]:
        gancho.append({"linhas": [l["texto"] for l in b["linhas"]], "tamanhos": [l["tam"] for l in b["linhas"]],
                       "cores": [l.get("cor", "branco") for l in b["linhas"]],
                       "tempos": [round(resolver(l["em"], palavras), 3) if l["em"] != 0 else 0 for l in b["linhas"]],
                       "ini": round(resolver(b["ini"], palavras), 3) if b["ini"] != 0 else 0})
    fim_gancho = resolver(cen["gancho"]["fim"], palavras)

    leg = cen["legenda"]
    legendas = grupos_legenda(palavras, leg["troca"], leg.get("quebrar_antes", []))
    sem = [(0, fim_gancho)] + [(resolver(a, palavras), resolver(b, palavras)) for a, b in leg.get("sem_legenda", [])]
    legendas = [g for g in legendas if not any(a - 0.01 <= g["ini"] < b - 0.01 for a, b in sem)]
    for g in legendas:
        for a, b in sem:
            if g["ini"] < a < g["fim"]:
                g["fim"] = round(a - 0.02, 3)

    ref_voz = nivel_evento_voz()
    sons = [{**s, "t": round(resolver(s["em"], palavras) + s.get("desl", 0), 3)} for s in cen["sons"]]
    sons_usados = efeitos(sons, quadros, ref_voz)

    pb = [[round(tr["inicio"], 3), round(tr["inicio"] + tr["quadros"] / FPS, 3)] for tr in trechos if tr["pb"]]
    cta = cen["cta"]
    props = {
        "fps": FPS, "largura": 1080, "altura": 1920, "costura": 900, "rostoY": cen["rostoY"], "quadros": quadros,
        "cenas": cenas, "imagens": imagens, "gancho": gancho, "fimGancho": round(fim_gancho, 3), "ganchoTopo": cen["gancho"]["topo"],
        "legendas": legendas,
        "chaves": [{"ini": round(resolver(k["ini"], palavras), 3), "fim": round(resolver(k["fim"], palavras), 3),
                    "tempos": [round(resolver(l["em"], palavras), 3) for l in k["linhas"]],
                    "linhas": [{"texto": l["texto"], "estilo": l["estilo"]} for l in k["linhas"]]} for k in cen.get("chaves", [])],
        "pb": pb,
        "cta": {"ini": round(resolver(cta["ini"], palavras), 3), "rotulo": cta["rotulo"], "destino": cta["destino"], "modulo": cta["modulo"], "entrada": cta["entrada_ms"]},
        "mix": {"voz_lufs": -16, "clack_db_rel": cta["clack_db_rel"]},
        "sfx": True,
    }
    json.dump(props, open(os.path.join(PUB, "props.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"palavras": palavras, "trechos": trechos, "sons": sons_usados, "legendas": legendas,
               "cenas": [{"id": c["id"], "tipo": c["tipo"], "layout": c.get("layout"), "ini_s": round(c["ini_q"] / FPS, 3),
                          "fim_s": round(c["fim_q"] / FPS, 3), "dur_s": round((c["fim_q"] - c["ini_q"]) / FPS, 3)} for c in cenas]},
              open(os.path.join(TMP, "montagem.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"voz {voz_q} q ({voz_q / FPS:.2f} s) · Reel {quadros} q ({quadros / FPS:.2f} s) · {len(cenas)} cenas · {len(legendas)} legendas")
    for c in cenas:
        print(f"  {c['id']:<16} {c['tipo']:<6} {str(c.get('layout')):<6} {c['ini_q'] / FPS:6.2f} → {c['fim_q'] / FPS:6.2f}  ({(c['fim_q'] - c['ini_q']) / FPS:.2f} s)")


if __name__ == "__main__":
    main()
