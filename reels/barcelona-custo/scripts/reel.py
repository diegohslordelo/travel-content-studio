#!/usr/bin/env python3
"""Reel "Quanto custa Barcelona" · Narrado (docs/FORMATOS_TRELLO.md, formato 04; edição: docs/REFERENCIA_EDICAO_FORMATOS.md).
Duas versões (pedido do Diego, 03/12/2026): COM placar de dinheiro (só o gasto, sem tempo) e SEM placar. DS V2 no CTA
e, por pedido explícito do Diego, no placar da versão com placar.
REV2 (pedido do Diego, 04/12/2026): três variantes de edição, escolhidas pela variável VARIANTE (scripts/variante.py):
original (sem a f03, repetida), acelerada (a original com a voz acelerada por igual até 60 s) e cortes (sem acelerar, sem os
trechos menos úteis). Cada variante tem pastas próprias (public/<variante>/, _tmp/<variante>/), para uma não apagar a outra.

Rode de dentro de reels/barcelona-custo/, com VARIANTE=original|acelerada|cortes (a acelerada depois da original):
    python3 scripts/transcrever.py   # Whisper large-v3 e large-v3-turbo das 16 gravações
    python3 scripts/cortes.py        # texto e trechos de cada gravação (alinhamento forçado no bruto) → edicao.json
    python3 scripts/preparar.py      # voz decupada → public/<variante>/voz.wav, _tmp/<variante>/trechos.json
    python3 scripts/alinhar.py       # alinhamento forçado palavra a palavra → _tmp/<variante>/palavras.json
    python3 scripts/mapas.py         # dados dos mapas (Natural Earth e OpenStreetMap) → dados/mapa_*.json
    python3 scripts/reel.py props    # cenas.json + palavras → _tmp/<variante>/props.json (cenas, legendas, gancho, mapas, valores, CTA)
    python3 scripts/reel.py broll    # trechos do vlog recortados em 9:16 e estabilizados (mudos, HLG → SDR) → public/<variante>/broll/
    python3 scripts/reel.py sons     # faixa de efeitos (PDX_*; sem o keen, pedido do Diego) → public/<variante>/sfx.wav
    python3 scripts/reel.py render   # Remotion, composição "ReelBarcelona", as duas versões
    python3 scripts/reel.py master   # H.264 ≤ 92 MB, −14 LUFS integrados, pico ≤ −1 dBTP → revN/reel_barcelona-custo_revN_<variante>_{com,sem}-placar.mp4 (+ prévias)
    python3 scripts/reel.py capa     # capa 1080 × 1920 (quadro do gancho completo; só na variante original)
    python3 scripts/reel.py quadros  # folhas de QA (um quadro por cena e um por segundo, das duas versões)
    python3 scripts/reel.py conferir # medições do QA → _tmp/<variante>/conferir_{com,sem}.json
    python3 scripts/reel.py tudo     # props, broll, sons, props, render, master, capa, quadros, conferir
A revisão de saída é a da variável REV (padrão rev3; a REV1 e a REV2 se refazem pelos commits delas, d70011c e 3f13302). Desde a REV3, a cena pode vir de um clipe bruto do Drive (video.fonte = "IMG_xxxx", lido de fonte/clipes/IMG_xxxx.MOV). VERSOES=com ou VERSOES=sem limita render/master/quadros/conferir a uma versão.
"""
import json, os, re, shutil, subprocess, sys
import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(AQUI)
REV = os.environ.get("REV", "rev3")
NOME = "barcelona-custo"
COMPOSICAO = "ReelBarcelona"
VERSOES = os.environ.get("VERSOES", "com,sem").split(",")
MASTER = "fonte/master/master_bcn.mov"
REMOTION = os.path.normpath(os.path.join(AQUI, "..", "..", "design-system", "remotion"))
sys.path.insert(0, os.path.join(AQUI, "scripts"))
import variante as V  # noqa: E402

VAR = V.VAR
TMP = V.TMP  # _tmp/<variante>
PUBLIC = os.path.join(AQUI, V.PUB)  # public/<variante>: é a pasta pública do Remotion (voz.wav, sfx.wav, broll/)
SONS_DIR = os.path.normpath(os.path.join(AQUI, "..", "..", "design-system", "sons", "externos"))
FPS = 30
SR = 48000
CHROMES = ["/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell",
           "/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell"]
CHROME = next((c for c in CHROMES if os.path.exists(c)), "")
AMBAR = "#E0AE5C"
TM = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"


def sh(cmd, cwd=None):
    print("  $", " ".join(cmd)[:220])
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode:
        sys.exit(f"falhou: {cmd[0]}")


def ler(n):
    return json.load(open(n, encoding="utf-8"))


def norm(w):
    return re.sub(r"[^a-z0-9áàâãéêíóôõúüç]", "", w.lower())


class Ancoras:
    """Resolve 'fala:palavra#n±s' (início da palavra) e números no tempo do Reel."""

    def __init__(self, palavras):
        self.p = palavras

    def palavra(self, ref):
        fala, resto = ref.split(":")
        n = 1
        if "#" in resto:
            resto, n = resto.split("#"); n = int(n)
        achou = [w for w in self.p if w["fala"] == fala and norm(w["texto"]) == norm(resto)]
        if len(achou) < n:
            sys.exit(f"âncora não encontrada: {ref}")
        return achou[n - 1]

    def __call__(self, a):
        if isinstance(a, (int, float)):
            return float(a)
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", a.strip())
        base, delta = m.group(1), float(m.group(2) or 0)
        if ":" not in base:
            return float(base) + delta
        return self.palavra(base)["ini"] + delta


# ---------------------------------------------------------------- legendas (grupos de 1 a 4 palavras, uma linha)
FUNCIONAIS = {"de", "do", "da", "dos", "das", "o", "a", "os", "as", "e", "que", "pra", "pro", "na", "no", "em", "um", "uma", "para",
              "com", "se", "me", "te", "eu", "ao", "isso", "esse", "essa", "mais", "tudo", "ele", "você", "nós", "lá", "aqui"}
PARES = [("sagrada", "família"), ("parque", "güell"), ("camp", "nou"), ("72", "horas"), ("27", "euros"), ("e", "50"), ("49", "euros"),
         ("426", "euros"), ("31", "euros"), ("91", "euros"), ("30", "euros"), ("455", "euros"), ("2.750", "reais"), ("20", "km"),
         ("primeiro", "dia"), ("por", "pessoa"), ("por", "dia"), ("para", "o"), ("o", "casal"), ("de", "trem"), ("de", "rua"),
         ("café", "da"), ("da", "manhã"), ("mais", "ou"), ("ou", "menos"), ("vale", "a"), ("a", "pena"), ("seu", "dinheiro"),
         ("próxima", "viagem"), ("pontos", "turísticos"), ("bairro", "gràcia,"), ("pouco", "mais"), ("metrô", "e"), ("e", "ônibus"),
         ("por", "isso"), ("isso", "que"), ("euros", "e")]



def limpo(w):
    return w.strip().rstrip(".,:;")


_METRICA = None


def largura_legenda(txt):
    """Largura em px do texto em Inter 800, 66 px (avanço dos glifos da fonte usada no render)."""
    global _METRICA
    if _METRICA is None:
        from fontTools.ttLib import TTFont
        ft = TTFont(os.path.join(REMOTION, "node_modules/@fontsource/inter/files/inter-latin-800-normal.woff2"))
        _METRICA = (ft["head"].unitsPerEm, ft.getBestCmap(), ft["hmtx"])
    upm, cmap, hm = _METRICA
    return sum(hm[cmap.get(ord(ch), cmap[ord("?")])][0] for ch in txt) / upm * 66


LARGURA_MAX = 800  # centrada em x 540, a linha fica dentro da zona segura (x 72–944) até 808 px; 8 px de folga


def custo(grupo):
    txt = " ".join(limpo(w["texto"]) for w in grupo)
    c = 0.0
    if len(grupo) > 5 or largura_legenda(txt) > LARGURA_MAX:
        c += 1000
    if len(grupo) == 5:
        c += 6  # 5 palavras só se forem curtas e evitarem uma quebra ruim (o limite de 4 é julgamento, FORMATOS_REELS.md, 6)
    c += ((len(txt) - 17) / 6) ** 2
    if len(grupo) > 1 and norm(grupo[-1]["texto"]) in FUNCIONAIS:
        c += 20 if norm(grupo[-1]["texto"]) == "e" else 10
    if len(grupo) == 1 and norm(grupo[0]["texto"]) in FUNCIONAIS:
        c += 4
    if len(grupo) == 1 and norm(grupo[0]["texto"]) == "e":
        c += 40  # "e" sozinho na tela
    if all(norm(w["texto"]) in FUNCIONAIS for w in grupo):
        c += 15  # grupo só de palavras funcionais ("e a")
    if any(norm(w["texto"]) == "e" for w in grupo[1:]):
        c += 8  # 'e' no meio do grupo: a oração nova começa no grupo seguinte (FORMATOS_REELS.md, 6)
    return c


def corta_par(a, b):
    return (limpo(a["texto"]).lower(), limpo(b["texto"]).lower()) in PARES


def agrupa(frase):
    """Divisão de custo mínimo (programação dinâmica): ~17 caracteres, não termina em palavra funcional, não separa nomes."""
    n = len(frase)
    melhor = [0.0] + [1e9] * n
    corte = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 5), j):
            c = melhor[i] + custo(frase[i:j])
            if 0 < i < n and corta_par(frase[i - 1], frase[i]):
                c += 20
            if c < melhor[j]:
                melhor[j], corte[j] = c, i
    grupos, j = [], n
    while j > 0:
        grupos.append(frase[corte[j]:j]); j = corte[j]
    return grupos[::-1]


def legendas(pal, ocultar_ate):
    vis = [w for w in pal if w["ini"] >= ocultar_ate - 0.02]
    frases, atual = [], []
    for w in vis:
        if atual and atual[-1]["fala"] != w["fala"]:
            frases.append(atual); atual = []
        atual.append(w)
        if re.search(r"[.,:;!?]$", w["texto"]):
            frases.append(atual); atual = []
    if atual:
        frases.append(atual)
    grupos = [g for f in frases for g in agrupa(f)]
    out = []
    for k, g in enumerate(grupos):
        ini = g[0]["ini"] - 0.05
        prox = grupos[k + 1][0]["ini"] - 0.05 if k + 1 < len(grupos) else None
        fim = prox if prox is not None and prox - g[-1]["fim"] < 0.6 else g[-1]["fim"] + 0.3
        out.append({"p": [{"t": limpo(w["texto"]), "i": round(w["ini"], 3), "f": round(w["fim"], 3)} for w in g],
                    "ini": round(ini, 3), "fim": round(fim, 3)})
    return out


# ---------------------------------------------------------------- props
def medir_lufs(arq):
    import pyloudnorm as pyln
    x, sr = sf.read(arq)
    if x.ndim > 1:
        x = x.mean(axis=1)
    return pyln.Meter(sr).integrated_loudness(x)


def contexto():
    pal = ler(f"{TMP}/palavras.json")
    return pal, Ancoras(pal), sf.info(os.path.join(PUBLIC, "voz.wav")).duration


def largura_anton(txt, tam):
    """Largura em px do texto em Anton (avanço dos glifos da fonte usada no render)."""
    from fontTools.ttLib import TTFont
    ft = TTFont(os.path.join(REMOTION, "node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2"))
    upm, cmap, hm = ft["head"].unitsPerEm, ft.getBestCmap(), ft["hmtx"]
    return sum(hm[cmap.get(ord(ch), cmap[ord("?")])][0] for ch in txt) / upm * tam


def props():
    pal, A, total = contexto()
    c = V.cenas()
    quadros = int(round(total * FPS))
    c["cenas"] = sorted(c["cenas"], key=lambda s: A(s["ini"]))  # a variante pode trocar a ordem (cortes: metrô antes do ônibus)
    inis = [A(s["ini"]) for s in c["cenas"]]
    cenas = []
    for k, s in enumerate(c["cenas"]):
        ini = inis[k]
        fim = inis[k + 1] if k + 1 < len(inis) else total
        e = {"id": s["id"], "ini_q": round(ini * FPS), "fim_q": round(fim * FPS), "video": f"broll/{s['id']}.mp4", "kb": s.get("kb", [1.0, 1.04]), "pre_q": 0}
        if "mapa" in s:
            e["mapa"] = s["mapa"]
        cenas.append(e)
    g = c["gancho"]
    fim_gancho = A(g["fim"])
    linhas = []
    for l in g["linhas"]:
        tam = l["tam"]
        if not tam:  # maior tamanho que cabe na largura útil (x 72–944)
            tam = int(872 / largura_anton(l["texto"], 100) * 100)
        linhas.append({"texto": l["texto"], "tam": tam, "em": round(A(l["em"]), 3), "cor": AMBAR if l.get("cor") == "ambar" else None,
                       "largura": round(largura_anton(l["texto"], tam))})
    cta_ini = A(c["cta"]["ini"])
    m = c["mapas"]
    mapas = {
        "espanha": {k: round(A(v), 3) for k, v in m["espanha"].items()},
        "bcn": {k: round(A(v), 3) for k, v in m["bcn"].items() if k != "nota"},
    }
    mapas_dados = {n: ler(f"dados/mapa_{n}.json") for n in ["espanha", "bcn"]}  # vão nas props (o componente desenha o SVG)
    valores, acum = [], 0.0
    for v in c["valores"]:
        acum += v["soma"]
        valores.append({"em": round(A(v["em"]), 3), "rotulo": v["rotulo"], "valor": v["valor"], "mais": v.get("mais"), "notaMais": v.get("nota_mais"),
                        "soma": v["soma"], "total": round(acum, 2)})
    t = c["total"]
    p = {
        "fps": FPS, "largura": 1080, "altura": 1920, "quadros": quadros, "cenas": cenas,
        "gancho": {"topo": g["topo"], "fim": round(fim_gancho, 3), "linhas": linhas},
        "legendas": legendas(pal, fim_gancho), "legendaY": 1320,
        "mapas": mapas, "mapasDados": mapas_dados,
        "valores": valores,
        "placar": {"ligar": round(A(c["placar"]["ligar"]), 3), "desligar": round(A(c["placar"]["desligar"]), 3)},
        "total": {"em": round(A(t["em"]), 3), "valorEm": round(A(t["valor_em"]), 3), "reaisEm": round(A(t["reais_em"]), 3), "pessoaEm": round(A(t["pessoa_em"]), 3), "valor": t["valor"], "reais": t["reais"],
                  "fim": round(A(c["placar"]["desligar"]), 3)},
        "comPlacar": True,
        "cta": {"ini": round(cta_ini, 3), "rotulo": c["cta"]["rotulo"], "destino": c["cta"]["destino"], "tamanho": c["cta"].get("tamanho", "G"), "entrada": round((A(c["cta"]["entrada"]) - cta_ini) * 1000)},
        "mix": {"voz_lufs": round(medir_lufs(os.path.join(PUBLIC, "voz.wav")), 2), "clack_db_rel": -6},
        "sfx": os.path.exists(os.path.join(PUBLIC, "sfx.wav")),
    }
    json.dump(p, open(f"{TMP}/props.json", "w"), ensure_ascii=False)
    for ver in ["com", "sem"]:
        json.dump({**p, "comPlacar": ver == "com"}, open(f"{TMP}/props_{ver}.json", "w"), ensure_ascii=False)
    print(f"[{VAR}] props: {len(cenas)} cenas, {quadros} quadros ({total:.2f} s), {len(p['legendas'])} grupos de legenda, voz {p['mix']['voz_lufs']:.1f} LUFS")
    print("  gancho: " + " | ".join(f"{l['texto']} {l['tam']} px ({l['largura']} px) em {l['em']:.2f}" for l in linhas) + f" · fim {fim_gancho:.2f}")
    for e in cenas:
        d = (e["fim_q"] - e["ini_q"]) / FPS
        aviso = "  ← < 2 s" if d < 1.98 else ("  ← > 3 s" if d > 3.05 else "")
        print(f"  {e['ini_q'] / FPS:6.2f}–{e['fim_q'] / FPS:6.2f} ({d:4.2f} s) {e['id']}{aviso}")
    print("  valores: " + " | ".join(f"{v['em']:.2f} {v['rotulo']} {v['valor']} → €{v['total']:.2f}" for v in valores))
    print("  legendas: " + " | ".join(" ".join(w["t"] for w in gr["p"]) for gr in p["legendas"]))
    return p


# ---------------------------------------------------------------- broll estabilizado
def info_video(arq):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration", "-of", "json", arq],
                                  capture_output=True, text=True).stdout)
    st = s["streams"][0]
    w, h = st["width"], st["height"]
    rot = 0
    for sd in st.get("side_data_list", []):
        rot = int(sd.get("rotation", 0))
    if abs(rot) == 90:
        w, h = h, w
    num, den = map(int, st["r_frame_rate"].split("/"))
    return w, h, num / den, float(s["format"]["duration"])


def trajetoria(arq, t0, dur, w, h, fps_src, regiao, larg=360):
    """Deslocamento quadro a quadro (correlação de fase) medido só na região que vai aparecer (a janela 9:16 da cena),
    para que a paralaxe do resto do quadro (um poste em primeiro plano, o bonde andando) não entre na conta. Em pixels da fonte."""
    import cv2
    x0, y0, rw, rh = [int(v) // 2 * 2 for v in regiao]
    H = int(round(rh * larg / rw / 2) * 2)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", arq, "-t", f"{dur:.3f}", "-vf", f"crop={rw}:{rh}:{x0}:{y0},scale={larg}:{H}", "-pix_fmt", "gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    n = len(pcm) // (larg * H)
    fr = np.frombuffer(pcm, dtype=np.uint8)[:n * larg * H].reshape(n, H, larg).astype(np.float64)
    jan = np.hanning(larg)[None, :] * np.hanning(H)[:, None]
    dx, dy = [0.0], [0.0]
    for a, b in zip(fr[:-1], fr[1:]):
        (sx, sy), _ = cv2.phaseCorrelate(a, b, jan)
        dx.append(sx); dy.append(sy)
    esc = rw / larg
    return np.cumsum(dx) * esc, np.cumsum(dy) * esc


def suave(x, sigma):
    if len(x) < 3 or sigma <= 0:
        return x.copy()
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    # pontas por reflexão ímpar (extrapolação linear): numa panorâmica a média não "trava" no começo e no fim do trecho
    return np.convolve(np.pad(x, (r, r), mode="reflect", reflect_type="odd"), k, mode="valid")


def recorta(arq, t0, dur, w, h, fps_src, xs, ys, cw, ch, nq, saida):
    """Decodifica o trecho em resolução cheia (HLG → SDR) e tira, de cada quadro, a janela (xs[i], ys[i], cw, ch) com
    precisão de subpixel (warpAffine, Lanczos), já em 1080 × 1920; o ffmpeg converte para 30 qps e codifica."""
    import cv2
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", arq, "-t", f"{dur:.3f}", "-an", "-vf", f"{TM},format=rgb24",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", f"{fps_src:.6f}", "-i", "-",
                            "-vf", "fps=30,setsar=1", "-frames:v", str(nq), "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", saida],
                           stdin=subprocess.PIPE)
    tam = w * h * 3
    s = cw / 1080.0
    i = 0
    while True:
        buf = dec.stdout.read(tam)
        if len(buf) < tam:
            break
        q = np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 3)
        k = min(i, len(xs) - 1)
        M = np.array([[s, 0, xs[k]], [0, s, ys[k]]], dtype=np.float64)  # saída (1080 × 1920) → fonte
        out = cv2.warpAffine(q, M, (1080, 1920), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        try:
            enc.stdin.write(out.tobytes())
        except BrokenPipeError:
            break  # o codificador já tem os nq quadros
        i += 1
    dec.stdout.close(); dec.wait()
    try:
        enc.stdin.close()
    except BrokenPipeError:
        pass
    if enc.wait():
        sys.exit(f"falhou a codificação de {saida}")


def broll():
    """Cada trecho do acervo vira um vídeo 1080 × 1920 a 30 qps, mudo, com a conversão técnica HLG → SDR (Reinhard, npl 203; sem ajuste de cor), recortado em
    9:16 no foco da cena. Estabilização: a janela 9:16 acompanha o tremor (a trajetória menos a sua média de 1,2 s), dentro
    da margem do quadro 4K; o movimento intencional (panorâmica) fica. Nunca estica o take: se o trecho não cabe no plano,
    para com erro."""
    p = ler(f"{TMP}/props.json")
    c = {s["id"]: s for s in V.cenas()["cenas"]}
    os.makedirs(os.path.join(PUBLIC, "broll"), exist_ok=True)
    os.makedirs(f"{TMP}/broll", exist_ok=True)
    so = set(sys.argv[2:])  # reel.py broll <cena> ... refaz só essas cenas (dá para rodar listas diferentes em paralelo)
    for e in p["cenas"]:
        if so and e["id"] not in so:
            continue
        s = c[e["id"]]
        v = s["video"]
        arq = MASTER if v["fonte"] == "master" else f"fonte/clipes/{v['fonte']}.MOV"
        nq = e["fim_q"] - e["ini_q"] + e["pre_q"]
        t0 = v["in"] - e["pre_q"] / FPS
        w, h, fps_src, dur = info_video(arq)
        if v["fonte"] == "master":  # o plano do vlog termina no corte de cena seguinte (cortes do vlog do YouTube, dados/cortes_vlog.json)
            cs = ler("dados/cortes_vlog.json")["cortes_s"]
            depois = [x for x in cs if x > v["in"] + 0.05]
            antes = [x for x in cs if x <= v["in"] + 0.05]
            if depois and t0 + nq / FPS > depois[0] - 0.02:
                sys.exit(f"{e['id']}: {t0:.2f} + {nq / FPS:.2f} s passa do corte do vlog em {depois[0]:.2f} s: troque a entrada ou a imagem")
            if antes and t0 < antes[-1]:
                sys.exit(f"{e['id']}: a entrada {t0:.2f} s começa antes do corte do vlog em {antes[-1]:.2f} s")
        if t0 < 0 or t0 + nq / FPS > dur - 0.02:
            sys.exit(f"{e['id']}: o trecho ({t0:.2f} + {nq / FPS:.2f} s) não cabe no plano {v['fonte']} ({dur:.2f} s): troque a entrada ou a imagem")
        dest = os.path.join(PUBLIC, "broll", e["id"] + ".mp4")
        ja = None if so else broll_guardado(e["id"], v, t0, nq)
        if ja:
            r, arq_ja = ja
            if os.path.abspath(arq_ja) != os.path.abspath(dest):
                if os.path.exists(dest):
                    os.remove(dest)
                try:
                    os.link(arq_ja, dest)
                except OSError:
                    shutil.copy2(arq_ja, dest)
            r = {**r, "quadros_usados": nq, "arquivo": os.path.relpath(dest, AQUI)}
            if os.path.abspath(arq_ja) != os.path.abspath(dest):
                r["reaproveitado_de"] = os.path.relpath(arq_ja, AQUI)
            json.dump(r, open(f"{TMP}/broll/{e['id']}.json", "w"))
            print(f"  {e['id']:20} reaproveitado de {os.path.relpath(arq_ja, AQUI)} ({r.get('quadros', '?')} quadros ≥ {nq})")
            continue
        z = v.get("zoom", 1.10 if w > h else 1.0)
        if w / h > 9 / 16:
            ch = h / z; cw = ch * 9 / 16
        else:
            cw = w / z; ch = cw * 16 / 9
        cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
        fx, fy = v.get("foco", [0.5, 0.5])
        bx = min(max(0, fx * w - cw / 2), w - cw)
        by = min(max(0, fy * h - ch / 2), h - ch)
        dur_dec = nq / FPS + 0.1
        tx, ty = trajetoria(arq, t0, dur_dec, w, h, fps_src, (bx, by, cw, ch))
        sig = 1.2 * fps_src  # o que oscila em menos de ~1 s é balanço da mão; panorâmica e inclinação lentas ficam
        rx, ry = tx - suave(tx, sig), ty - suave(ty, sig)
        if not v.get("estabilizar", True):
            # plano em que a câmera se aproxima (escala, não deslocamento): a correlação de fase lê a aproximação como
            # tremor e empurraria a janela; fica o recorte fixo
            rx, ry = np.zeros_like(rx), np.zeros_like(ry)
        xs = np.clip(bx + rx, 0, w - cw); ys = np.clip(by + ry, 0, h - ch)
        resto = float(np.sqrt(np.mean((rx - (xs - bx)) ** 2 + (ry - (ys - by)) ** 2)))
        if os.path.exists(dest):  # pode ser um link físico para o recorte de outra variante ou revisão: gravar por cima mudaria o dela
            os.remove(dest)
        recorta(arq, t0, dur_dec, w, h, fps_src, xs, ys, cw, ch, nq, dest)
        tremor = float(np.sqrt(np.mean(rx ** 2 + ry ** 2)))
        r = {"cena": e["id"], "fonte": v["fonte"], "in": round(t0, 3), "out": round(t0 + nq / FPS, 3), "plano_s": round(dur, 2),
             "recorte": [cw, ch], "tremor_px_fonte": round(tremor, 2), "tremor_restante_px_fonte": round(resto, 2),
             "quadros": nq, "foco": v.get("foco", [0.5, 0.5]), "zoom": v.get("zoom"), "estabilizar": v.get("estabilizar", True),
             "arquivo": os.path.relpath(dest, AQUI)}
        json.dump(r, open(f"{TMP}/broll/{e['id']}.json", "w"))
        print(f"  {e['id']:20} {v['fonte']} {t0:.2f}–{t0 + nq / FPS:.2f} de {dur:.2f} s · recorte {cw}×{ch} · tremor {tremor:.1f} px → resta {resto:.1f} px")
    feitos = [ler(f"{TMP}/broll/{e['id']}.json") for e in p["cenas"] if os.path.exists(f"{TMP}/broll/{e['id']}.json")]
    json.dump(feitos, open(f"{TMP}/broll.json", "w"), indent=1)


_REV1 = None


def cenas_rev1():
    """O 'video' de cada cena no cenas.json do commit da REV1 (d70011c)."""
    global _REV1
    if _REV1 is None:
        r = subprocess.run(["git", "show", "d70011c:reels/barcelona-custo/cenas.json"], capture_output=True, text=True)
        _REV1 = {s["id"]: s["video"] for s in json.loads(r.stdout)["cenas"]} if r.returncode == 0 else {}
    return _REV1


def broll_guardado(cena, v, t0, nq):
    """Um recorte já pronto da mesma cena (outra variante da REV2 ou a REV1: public/broll/) com a mesma fonte, entrada, foco,
    zoom e estabilização e pelo menos nq quadros. O Remotion só mostra os nq primeiros quadros, então um recorte mais longo
    serve sem refazer (a acelerada usa os da original). Os recortes da REV1 não guardavam foco e zoom: valem os do cenas.json
    do commit dela (d70011c), porque a REV3 mudou o foco de algumas cenas."""
    import glob
    cands = sorted(glob.glob(f"_tmp/*/broll/{cena}.json")) + [f"_tmp/broll/{cena}.json"]
    for j in cands:
        if not os.path.exists(j):
            continue
        r = ler(j)
        if "reaproveitado_de" in r and r["reaproveitado_de"] != r.get("arquivo"):
            continue  # cópia de outro recorte: vale a fonte dela (um recorte que reaproveitou a si mesmo continua valendo)
        if "foco" not in r:  # recorte da REV1: foco e zoom são os do cenas.json do commit dela (a REV3 mudou alguns)
            v1 = cenas_rev1().get(cena)
            if v1 is None:
                continue
            r = {**r, "foco": v1.get("foco", [0.5, 0.5]), "zoom": v1.get("zoom"), "estabilizar": v1.get("estabilizar", True)}
        arq = r.get("arquivo") or os.path.join("public", "broll", cena + ".mp4")
        if not os.path.exists(arq):
            continue
        q = r.get("quadros", round((r["out"] - r["in"]) * FPS))
        mesmo = (r["fonte"] == v["fonte"] and abs(r["in"] - t0) < 0.002 and q >= nq
                 and r.get("foco", v.get("foco", [0.5, 0.5])) == v.get("foco", [0.5, 0.5])
                 and r.get("zoom", v.get("zoom")) == v.get("zoom")
                 and r.get("estabilizar", v.get("estabilizar", True)) == v.get("estabilizar", True))
        if mesmo:
            return r, arq
    return None


# ---------------------------------------------------------------- sons
def sons():
    import pyloudnorm as pyln
    from scipy.signal import resample_poly
    pal, A, total = contexto()
    c = V.cenas()
    n = int(total * SR)
    pista = np.zeros(n + SR)
    med = pyln.Meter(SR)
    voz_lufs = medir_lufs(os.path.join(PUBLIC, "voz.wav"))
    feitos = []
    for ev in c["sons"]:
        y, sr = sf.read(os.path.join(SONS_DIR, ev["som"] + ".wav"))
        if y.ndim > 1:
            y = y.mean(axis=1)
        if sr != SR:
            y = resample_poly(y, SR, sr)
        lufs = med.integrated_loudness(np.concatenate([y, np.zeros(SR)]))
        y = y * 10 ** ((voz_lufs + ev["rel_db"] - lufs) / 20)
        t = A(ev["em"])
        if ev.get("alinhar") == "pico":
            env = np.convolve(np.abs(y), np.ones(480) / 480, "same")
            t -= int(np.argmax(env)) / SR
        k = int(round(t * SR))
        a0 = max(0, -k)
        seg = y[a0:]
        k = max(0, k)
        m = min(len(seg), len(pista) - k)
        pista[k:k + m] += seg[:m]
        feitos.append({"som": ev["som"], "inicio_s": round(t, 3), "rel_db": ev["rel_db"], "nota": ev.get("nota", "")})
    pista = pista[:n + int(0.05 * SR)]
    sf.write(os.path.join(PUBLIC, "sfx.wav"), np.stack([pista, pista], axis=1).astype(np.float32) * 0.7071, SR, subtype="FLOAT")
    json.dump(feitos, open(f"{TMP}/sons.json", "w"), ensure_ascii=False, indent=1)
    for x in feitos:
        print(f"  {x['inicio_s']:6.2f} s  {x['som']:14} {x['rel_db']:+d} dB  {x['nota']}")


# ---------------------------------------------------------------- render, master, capa, quadros
def render():
    for ver in VERSOES:
        cmd = ["npx", "remotion", "render", "src/index.ts", COMPOSICAO, os.path.join(AQUI, TMP, f"reel_sem_master_{ver}.mov"),
               f"--props={os.path.join(AQUI, TMP, f'props_{ver}.json')}", f"--public-dir={PUBLIC}", "--concurrency=4",
               "--codec=h264", "--crf=14", "--audio-codec=pcm-16", "--log=warn"]
        if CHROME:
            cmd.append(f"--browser-executable={CHROME}")
        cmd += sys.argv[2:]
        sh(cmd, cwd=REMOTION)


def saida(ver):
    return f"{REV}/reel_{NOME}_{REV}_{VAR}_{ver}-placar.mp4"


def medir(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])
    return i, tp


TAMANHO_MAX_MB = 92  # o arquivo final vai para o git sem LFS (limite do GitHub: 100 MB por arquivo)


def video_final(ent, ver):
    """H.264 em 2 passagens com taxa calculada para o arquivo final caber em TAMANHO_MAX_MB (≈ 8,6 Mbps em 82,7 s; o Instagram recomprime)."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ent], capture_output=True, text=True).stdout)
    kbps = int(TAMANHO_MAX_MB * 8e3 / dur - 320 - 150)  # − áudio AAC 320k − folga do contêiner
    out = f"{TMP}/video_{ver}.mp4"
    log = f"{TMP}/x264_{ver}"
    base = ["ffmpeg", "-v", "error", "-y", "-i", ent, "-an", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.6)}k",
            "-bufsize", f"{kbps * 3}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-passlogfile", log]
    sh(base + ["-pass", "1", "-f", "mp4", os.devnull])
    sh(base + ["-pass", "2", "-movflags", "+faststart", out])
    print(f"  vídeo {ver}: {kbps} kbps, {os.path.getsize(out) / 1e6:.1f} MB")
    return out


def master():
    os.makedirs(REV, exist_ok=True)
    for ver in VERSOES:
        ent = f"{TMP}/reel_sem_master_{ver}.mov"
        sai = saida(ver)
        vid = video_final(ent, ver)
        i0, _ = medir(ent)
        ganho, alvo, pico = -14.0 - i0, -14.0, -1.0
        teto = pico - 0.4
        for _ in range(6):
            af = f"volume={ganho:.2f}dB,aresample=192000,alimiter=limit={10 ** (teto / 20):.4f}:attack=1:release=60:level=false,aresample=48000"
            sh(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", ent, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "320k",
                "-ar", "48000", "-movflags", "+faststart", sai])
            i, tp = medir(sai)
            print(f"  master {ver}: {i:.2f} LUFS, pico {tp:.2f} dBTP (ganho {ganho:.2f})")
            if abs(i - alvo) <= 0.1 and tp <= pico:
                break
            ganho += alvo - i
            if tp > pico:
                teto -= 0.3
        sh(["ffmpeg", "-v", "error", "-y", "-i", sai, "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "28", "-preset", "fast", "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", sai.replace(".mp4", "_previa.mp4")])


def capa():
    if VAR != "original":
        print(f"  [{VAR}] capa: só na variante original (o gancho é o mesmo nas três)")
        return
    p = ler(f"{TMP}/props.json")
    q = int(p["gancho"]["fim"] * FPS) - 10  # as três linhas do gancho já na tela
    cmd = ["npx", "remotion", "still", "src/index.ts", COMPOSICAO, os.path.join(AQUI, REV, f"capa_{NOME}_{REV}.jpg"), f"--frame={q}",
           f"--props={os.path.join(AQUI, TMP, 'props_sem.json')}", f"--public-dir={PUBLIC}", "--image-format=jpeg", "--jpeg-quality=92", "--log=warn"]
    if CHROME:
        cmd.append(f"--browser-executable={CHROME}")
    sh(cmd, cwd=REMOTION)


def quadros():
    p = ler(f"{TMP}/props.json")
    d = f"{REV}/qa_frames"
    os.makedirs(d, exist_ok=True)
    for ver in VERSOES:
        vid = saida(ver)
        tmp = f"{TMP}/qa"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        for i, c in enumerate(p["cenas"]):
            meio = (c["ini_q"] + c["fim_q"]) / 2 / FPS
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{meio:.3f}", "-i", vid, "-frames:v", "1", "-vf",
                f"scale=360:640,drawtext=text='{i + 1} {c['id']} {c['ini_q'] / FPS:.1f}s':x=8:y=8:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6", f"{tmp}/c{i:02d}.png"])
        sh(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c%02d.png", "-vf", "tile=10x3:padding=4", "-frames:v", "1", f"{d}/cenas_{VAR}_{ver}-placar.jpg"])
        sh(["ffmpeg", "-v", "error", "-y", "-i", vid, "-vf", "fps=1,scale=216:384,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=12x7:padding=3",
            "-frames:v", "1", f"{d}/um_por_segundo_{VAR}_{ver}-placar.jpg"])


def conferir():
    for ver in VERSOES:
        conferir_um(ver)


def conferir_um(ver):
    """Medições do QA: formato, loudness, duração de cada cena, largura das legendas, cortes no quadro certo."""
    from fontTools.ttLib import TTFont
    p = ler(f"{TMP}/props.json")
    vid = saida(ver)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height,r_frame_rate,sample_rate",
                                    "-of", "json", vid], capture_output=True, text=True).stdout)
    i, tp = medir(vid)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-af", "astats=metadata=0:reset=0", "-f", "null", "-"], capture_output=True, text=True)
    ft = TTFont(os.path.join(REMOTION, "node_modules/@fontsource/inter/files/inter-latin-800-normal.woff2"))
    upm, cmap, hm = ft["head"].unitsPerEm, ft.getBestCmap(), ft["hmtx"]
    larg = lambda s: sum(hm[cmap.get(ord(ch), cmap[ord("?")])][0] for ch in s) / upm * 66
    leg = [(" ".join(w["t"] for w in g["p"]), round(larg("\u00a0".join(w["t"] for w in g["p"])))) for g in p["legendas"]]
    durs = [(c["id"], round((c["fim_q"] - c["ini_q"]) / FPS, 2)) for c in p["cenas"]]
    # cortes detectados no vídeo final × início das cenas
    sc = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", "scale=270:480,select='gt(scene,0.25)',metadata=print:file=-", "-an", "-f", "null", "-"],
                        capture_output=True, text=True).stdout
    cortes = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sc)]
    desvios = []
    for c in p["cenas"][1:]:
        t = c["ini_q"] / FPS
        perto = min(cortes, key=lambda x: abs(x - t)) if cortes else None
        desvios.append({"cena": c["id"], "inicio": round(t, 3), "corte_detectado": perto, "desvio_s": round(abs(perto - t), 3) if perto is not None else None})
    out = {"arquivo": vid, "ffprobe": pr, "lufs": i, "pico_dbtp": tp, "cenas": durs, "legendas": leg, "maior_legenda_px": max(x[1] for x in leg),
           "cortes": desvios}
    json.dump(out, open(f"{TMP}/conferir_{ver}.json", "w"), ensure_ascii=False, indent=1)
    print(f"  {vid}: {float(pr['format']['duration']):.2f} s · {i:.1f} LUFS · pico {tp:.1f} dBTP")
    print(f"  cenas: menor {min(d for _, d in durs):.2f} s, maior {max(d for _, d in durs):.2f} s, média {np.mean([d for _, d in durs]):.2f} s")
    print(f"  legendas: {len(leg)} grupos, a maior {out['maior_legenda_px']} px")
    ok = [d for d in desvios if d["desvio_s"] is not None and d["desvio_s"] <= 0.05]
    print(f"  cortes: {len(ok)} de {len(desvios)} no quadro da cena (±0,05 s); sem corte detectado: "
          + ", ".join(f"{d['cena']}({d['desvio_s']})" for d in desvios if d not in ok))


if __name__ == "__main__":
    passo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    passos = {"props": props, "broll": broll, "sons": sons, "render": render, "master": master, "capa": capa, "quadros": quadros, "conferir": conferir}
    if passo == "tudo":
        for k in ["props", "broll", "sons", "props", "render", "master", "capa", "quadros", "conferir"]:
            passos[k]()
    else:
        passos[passo]()
