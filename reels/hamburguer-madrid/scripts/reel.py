#!/usr/bin/env python3
"""Reel do hambúrguer (Hundred Burgers, Madrid) · Narrado (docs/FORMATOS_TRELLO.md, formato 04; edição: docs/REFERENCIA_EDICAO_FORMATOS.md).
Mesmo pipeline do Reel da Disney (reels/disney-atracoes/scripts/reel.py, branch claude/new-session-a5toxu). DS V2 só no CTA.

Duas versões (pedido do Diego, 07/12/2026), escolhidas pela variável VERSAO:
    VERSAO=A  tudo recortado em 9:16 do vídeo horizontal
    VERSAO=B  os planos só de comida ("comida": true em cenas.json) entram inteiros, na horizontal "em pé"
              (girados 90° no sentido horário); o resto recortado em 9:16 como na A

Rode de dentro de reels/hamburguer-madrid/:
    python3 scripts/limpar_voz.py 30 2 0.5   # eco e ruído das 11 gravações → _tmp/voz/
    python3 scripts/alinhar.py               # alinhamento forçado palavra a palavra por take
    python3 scripts/decupar.py               # voz decupada → public/voz.wav, _tmp/palavras.json (tempo do Reel)
    VERSAO=A python3 scripts/reel.py tudo    # props, broll, sons, render, master, capa, quadros, conferir
    REV=rev2 VERSAO=M python3 scripts/reel.py tudo   # REV2: versão mesclada (batata e Johnny Drama "em pé", o resto vertical)
    VERSAO=B python3 scripts/reel.py tudo
A revisão de saída é a da variável REV (padrão rev1).
"""
import json, os, re, shutil, subprocess, sys
import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(AQUI)
REV = os.environ.get("REV", "rev1")
NOME = "hamburguer-madrid"
VERSAO = os.environ.get("VERSAO", "A").upper()
assert VERSAO in ("A", "B", "M"), "VERSAO tem de ser A, B ou M (mesclada, REV2)"
PROPS = f"_tmp/props_{VERSAO}.json"
SAIDA = f"{REV}/reel_{NOME}_{REV}" if VERSAO == "M" else f"{REV}/reel_{NOME}_{REV}_{VERSAO}"
REMOTION = os.path.normpath(os.path.join(AQUI, "..", "..", "design-system", "remotion"))
PUBLIC = os.path.join(AQUI, "public")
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
        fala, resto = ref.split(":", 1)  # a palavra pode ter ":" (19:40)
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
PARES = [("the", "hundred"), ("johnny", "drama"), ("dry", "aged"), ("pulled", "pork"), ("batata", "frita"), ("melhor", "hambúrguer"),
         ("do", "mundo"), ("3", "anos"), ("anos", "consecutivos"), ("em", "madrid"), ("em", "salvador"), ("duas", "cocas"), ("dois", "hambúrgueres"),
         ("horário", "marcado"), ("sem", "reserva"), ("pedido", "obrigatório"), ("60", "dias"), ("na", "vida"), ("me", "diz"), ("a", "expectativa"),
         ("o", "singular"), ("a", "batata"), ("a", "carne"), ("por", "3"), ("chegar", "sabendo"), ("a", "entrada"), ("melhor", "burger"), ("burger", "do")]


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
    pal = ler("_tmp/palavras.json")
    return pal, Ancoras(pal), sf.info("public/voz.wav").duration


def props():
    pal, A, total = contexto()
    c = ler("cenas.json")
    from PIL import Image
    quadros = int(round(total * FPS))
    inis = [A(s["ini"]) for s in c["cenas"]]
    cenas = []
    for k, s in enumerate(c["cenas"]):
        ini = inis[k]
        fim = inis[k + 1] if k + 1 < len(inis) else total
        e = {"id": s["id"], "ini_q": round(ini * FPS), "fim_q": round(fim * FPS), "kb": s.get("kb", [1.0, 1.04])}
        if "video" in s:
            e.update(tipo="video", src=f"broll/{arquivo_broll(s)}")
        elif "imagem" in s:
            im = s["imagem"]
            os.makedirs(PUBLIC, exist_ok=True)
            if "quadro" in s:
                # quadro parado de um plano do acervo (conversão técnica HLG → SDR, sem ajuste de cor)
                nome = f"quadro_{s['id']}.png"
                quadro(s, os.path.join(PUBLIC, nome))
            else:
                nome = im["arquivo"]
                shutil.copy(f"fonte/internet/{nome}", os.path.join(PUBLIC, nome))
            w, h = Image.open(os.path.join(PUBLIC, nome)).size
            e.update(tipo="imagem", src=nome, pan={"de": im["de"], "para": im["para"], "w": w, "h": h}, kb=s.get("kb", [1.0, 1.0]))
        else:
            e.update(tipo=s["grafismo"], kb=[1.0, 1.0])
        pre = c["transicoes"][s["entrada"]] if "entrada" in s else 0.0
        e["pre_q"] = round(pre * FPS)
        if "entrada" in s:
            e["entrada"] = s["entrada"]
        cenas.append(e)
    g = c["gancho"]
    fim_gancho = A(g["fim"])
    cta_ini = A(c["cta"]["ini"])
    cor = lambda x: AMBAR if x == "ambar" else None
    rot = [{"texto": r["texto"], "tam": r["tam"], "y": r["y"], "cor": cor(r.get("cor")), "em": round(A(r["em"]), 3), "ate": round(A(r["ate"]), 3)} for r in c["rotulos"]]
    n = c["noticia"]
    noticia = {"em": round(A(n["em"]), 3), "ate": round(A(n["ate"]), 3), "veiculo": n["veiculo"], "data": n["data"], "titulo": n["titulo"],
               "destaque": n["destaque"], "marcar": round(A(n["marcar_em"]), 3)}
    cc = c["conta"]
    sc = next(s for s in c["cenas"] if s.get("grafismo") == "conta")
    ini_conta = A(sc["ini"])
    num = lambda x: float(re.sub(r"[^\d,]", "", x).replace(",", "."))
    valor_em = A(cc["valor_em"]) if "valor_em" in cc else ini_conta
    real_em = A(cc["real_em"]) if ":" in cc["real_em"] else ini_conta + float(cc["real_em"])
    conta = {"ini": round(ini_conta, 3), "valor_em": round(valor_em, 3), "euro": num(cc["euro"]), "real": num(cc["real"]), "real_em": round(real_em, 3),
             "itens": [{"texto": it["texto"], "em": round(A(it["em"]), 3)} for it in cc["itens"]]}
    fa = c.get("fundo_animacoes")
    fundo_anim = None
    if fa:
        quadro({"id": "fundo_animacoes", "quadro": fa["quadro"]}, os.path.join(PUBLIC, "fundo_animacoes.png"))
        fw, fh = Image.open(os.path.join(PUBLIC, "fundo_animacoes.png")).size
        fundo_anim = {"src": "fundo_animacoes.png", "w": fw, "h": fh, "foco": fa["foco"], "opacidade": fa["opacidade"]}
    hz = c.get("horario")
    horario = {"de": hz["de"], "para": hz["para"], "troca": round(A(hz["troca"]), 3)} if hz else None
    p = {
        "versao": VERSAO, "fps": FPS, "horario": horario, "fundoAnim": fundo_anim, "largura": 1080, "altura": 1920, "quadros": quadros, "cenas": cenas, "transDur": c["transicoes"],
        "gancho": {"topo": g["topo"], "fim": round(fim_gancho, 3),
                   "linhas": [{"texto": l["texto"], "tam": l["tam"], "em": round(A(l["em"]), 3), "cor": AMBAR if l.get("cor") == "ambar" else None} for l in g["linhas"]]},
        "legendas": legendas(pal, fim_gancho), "legendaY": 1320, "rotulos": rot, "noticia": noticia, "conta": conta,
        "cta": {"ini": round(cta_ini, 3), "rotulo": c["cta"]["rotulo"], "destino": c["cta"]["destino"], "entrada": round((A(c["cta"]["entrada"]) - cta_ini) * 1000)},
        "mix": {"voz_lufs": round(medir_lufs("public/voz.wav"), 2), "clack_db_rel": -6},
        "sfx": os.path.exists(os.path.join(PUBLIC, "sfx.wav")),
    }
    json.dump(p, open(PROPS, "w"), ensure_ascii=False)
    print(f"props {VERSAO}: {len(cenas)} cenas, {quadros} quadros ({total:.2f} s), {len(p['legendas'])} grupos de legenda, voz {p['mix']['voz_lufs']:.1f} LUFS")
    for e in cenas:
        d = (e["fim_q"] - e["ini_q"]) / FPS
        aviso = "  ← < 2 s" if d < 1.98 else ("  ← > 3 s" if d > 3.05 else "")
        print(f"  {e['ini_q'] / FPS:6.2f}–{e['fim_q'] / FPS:6.2f} ({d:4.2f} s) {e['id']}{aviso}")
    print("  legendas: " + " | ".join(" ".join(w["t"] for w in gr["p"]) for gr in p["legendas"]))
    return p


# ---------------------------------------------------------------- broll estabilizado
def quadro(s, saida):
    """Um quadro do plano (s['quadro'] = fonte, t, orient), orientado e convertido para SDR, em PNG."""
    q = s["quadro"]
    arq, pre, vf, w, h, fps_src, dur, hlg = geometria({"id": s["id"], "video": {"fonte": q["fonte"], "orient": q.get("orient", "auto")}})
    sh(["ffmpeg", "-v", "error", "-y", *pre, "-ss", f"{q['t']:.3f}", "-i", arq, "-frames:v", "1", "-vf", ",".join(vf + ([TM] if hlg else []) + ["format=rgb24"]), saida])


def girar(s):
    """Versão B: plano só de comida entra inteiro, na horizontal "em pé" (girado 90° no sentido horário)."""
    return (VERSAO == "B" and bool(s.get("comida"))) or (VERSAO == "M" and bool(s.get("em_pe")))


def arquivo_broll(s):
    return f"{s['id']}_em_pe.mp4" if girar(s) else f"{s['id']}.mp4"


def geometria(s):
    """Arquivo, argumentos antes do -i, filtros de orientação, tamanho já orientado, qps, duração e se é HLG.
    'auto': como o arquivo diz; 'bruto': ignora a rotação gravada (o iPhone marcou retrato com o celular deitado);
    'bruto180': idem, girado 180°. Na versão B, o plano de comida ainda gira 90° no sentido horário (transpose=clock)."""
    v = s["video"]
    arq = f"fonte/clipes/{v['fonte']}"
    st = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height,r_frame_rate,color_transfer:stream_side_data=rotation:format=duration", "-of", "json", arq],
                                   capture_output=True, text=True).stdout)
    x = st["streams"][0]
    w, h = x["width"], x["height"]
    rot = 0
    for sd in x.get("side_data_list", []):
        rot = int(sd.get("rotation", 0))
    o = v.get("orient", "auto")
    pre, vf = [], []
    if o in ("bruto", "bruto180"):
        pre = ["-noautorotate"]
        if o == "bruto180":
            vf.append("hflip,vflip")
    elif abs(rot) == 90:
        w, h = h, w
    if girar(s):
        vf.append("transpose=clock"); w, h = h, w
    num, den = map(int, x["r_frame_rate"].split("/"))
    return arq, pre, vf, w, h, num / den, float(st["format"]["duration"]), x.get("color_transfer") == "arib-std-b67"


def trajetoria(arq, pre, vf, t0, dur, w, h, fps_src, regiao, larg=360):
    """Deslocamento quadro a quadro (correlação de fase) medido só na região que vai aparecer (a janela 9:16 da cena),
    para que a paralaxe do resto do quadro (um poste em primeiro plano, o bonde andando) não entre na conta. Em pixels da fonte."""
    import cv2
    x0, y0, rw, rh = [int(v) // 2 * 2 for v in regiao]
    H = int(round(rh * larg / rw / 2) * 2)
    pcm = subprocess.run(["ffmpeg", "-v", "error", *pre, "-ss", f"{t0:.3f}", "-i", arq, "-t", f"{dur:.3f}", "-vf", ",".join(vf + [f"crop={rw}:{rh}:{x0}:{y0},scale={larg}:{H}"]), "-pix_fmt", "gray",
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


def recorta(arq, pre, vf, hlg, t0, dur, w, h, fps_src, xs, ys, cw, ch, nq, saida):
    """Decodifica o trecho em resolução cheia (HLG → SDR) e tira, de cada quadro, a janela (xs[i], ys[i], cw, ch) com
    precisão de subpixel (warpAffine, Lanczos), já em 1080 × 1920; o ffmpeg converte para 30 qps e codifica."""
    import cv2
    dec = subprocess.Popen(["ffmpeg", "-v", "error", *pre, "-ss", f"{t0:.3f}", "-i", arq, "-t", f"{dur:.3f}", "-an", "-vf", ",".join(vf + ([TM] if hlg else []) + ["format=rgb24"]),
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
    p = ler(PROPS)
    c = {s["id"]: s for s in ler("cenas.json")["cenas"]}
    os.makedirs(os.path.join(PUBLIC, "broll"), exist_ok=True)
    os.makedirs("_tmp/broll", exist_ok=True)
    so = {a for a in sys.argv[2:] if not a.startswith("--")}  # reel.py broll <cena> ... refaz só essas cenas (dá para rodar listas diferentes em paralelo)
    for e in p["cenas"]:
        if so and e["id"] not in so:
            continue
        s = c[e["id"]]
        if "video" not in s:
            continue
        v = s["video"]
        saida = os.path.join(PUBLIC, "broll", arquivo_broll(s))
        if VERSAO == "B" and not girar(s) and os.path.exists(saida) and "--refazer" not in sys.argv:
            continue  # igual à versão A
        arq, pre, vf, w, h, fps_src, dur, hlg = geometria(s)
        nq = e["fim_q"] - e["ini_q"] + e["pre_q"]
        t0 = v["in"] - e["pre_q"] / FPS
        if t0 < 0 or t0 + nq / FPS > dur - 0.02:
            sys.exit(f"{e['id']}: o trecho ({t0:.2f} + {nq / FPS:.2f} s) não cabe no plano {v['fonte']} ({dur:.2f} s): troque a entrada ou a imagem")
        z = v.get("zoom_em_pe", 1.04) if girar(s) else v.get("zoom", 1.10 if w > h else 1.05)
        if w / h > 9 / 16:
            ch = h / z; cw = ch * 9 / 16
        else:
            cw = w / z; ch = cw * 16 / 9
        cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
        fx, fy = v.get("foco", [0.5, 0.5])
        bx = min(max(0, fx * w - cw / 2), w - cw)
        by = min(max(0, fy * h - ch / 2), h - ch)
        dur_dec = nq / FPS + 0.1
        tx, ty = trajetoria(arq, pre, vf, t0, dur_dec, w, h, fps_src, (bx, by, cw, ch))
        sig = 1.2 * fps_src  # o que oscila em menos de ~1 s é balanço da mão; panorâmica e inclinação lentas ficam
        rx, ry = tx - suave(tx, sig), ty - suave(ty, sig)
        if not v.get("estabilizar", True):
            # plano em que a câmera se aproxima (escala, não deslocamento): a correlação de fase lê a aproximação como
            # tremor e empurraria a janela; fica o recorte fixo
            rx, ry = np.zeros_like(rx), np.zeros_like(ry)
        xs = np.clip(bx + rx, 0, w - cw); ys = np.clip(by + ry, 0, h - ch)
        resto = float(np.sqrt(np.mean((rx - (xs - bx)) ** 2 + (ry - (ys - by)) ** 2)))
        recorta(arq, pre, vf, hlg, t0, dur_dec, w, h, fps_src, xs, ys, cw, ch, nq, saida)
        tremor = float(np.sqrt(np.mean(rx ** 2 + ry ** 2)))
        r = {"cena": e["id"], "arquivo": os.path.basename(saida), "em_pe": girar(s), "fonte": v["fonte"], "in": round(t0, 3), "out": round(t0 + nq / FPS, 3), "plano_s": round(dur, 2),
             "recorte": [cw, ch], "tremor_px_fonte": round(tremor, 2), "tremor_restante_px_fonte": round(resto, 2)}
        json.dump(r, open(f"_tmp/broll/{os.path.basename(saida)}.json", "w"))
        print(f"  {e['id']:20} {v['fonte']} {t0:.2f}–{t0 + nq / FPS:.2f} de {dur:.2f} s · recorte {cw}×{ch} · tremor {tremor:.1f} px → resta {resto:.1f} px")
    nomes = [os.path.basename(e["src"]) for e in p["cenas"] if e["tipo"] == "video"]
    feitos = [ler(f"_tmp/broll/{n}.json") for n in nomes if os.path.exists(f"_tmp/broll/{n}.json")]
    json.dump(feitos, open(f"_tmp/broll_{VERSAO}.json", "w"), indent=1)


# ---------------------------------------------------------------- sons
def sons():
    import pyloudnorm as pyln
    from scipy.signal import resample_poly
    pal, A, total = contexto()
    c = ler("cenas.json")
    n = int(total * SR)
    pista = np.zeros(n + SR)
    med = pyln.Meter(SR)
    voz_lufs = medir_lufs("public/voz.wav")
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
    json.dump(feitos, open("_tmp/sons.json", "w"), ensure_ascii=False, indent=1)
    for x in feitos:
        print(f"  {x['inicio_s']:6.2f} s  {x['som']:14} {x['rel_db']:+d} dB  {x['nota']}")


# ---------------------------------------------------------------- render, master, capa, quadros
def render():
    cmd = ["npx", "remotion", "render", "src/index.ts", "ReelHamburguer", os.path.join(AQUI, "_tmp", f"reel_sem_master_{VERSAO}.mov"),
           f"--props={os.path.join(AQUI, PROPS)}", f"--public-dir={PUBLIC}", "--concurrency=4",
           "--codec=h264", "--crf=14", "--audio-codec=pcm-16", "--log=warn"]
    if CHROME:
        cmd.append(f"--browser-executable={CHROME}")
    cmd += sys.argv[2:]
    sh(cmd, cwd=REMOTION)


def medir(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])
    return i, tp


def master():
    os.makedirs(REV, exist_ok=True)
    ent = f"_tmp/reel_sem_master_{VERSAO}.mov"
    sai = f"{SAIDA}.mp4"
    i0, _ = medir(ent)
    ganho, alvo, pico = -14.0 - i0, -14.0, -1.0
    teto = pico - 0.4
    for _ in range(6):
        af = f"volume={ganho:.2f}dB,aresample=192000,alimiter=limit={10 ** (teto / 20):.4f}:attack=1:release=60:level=false,aresample=48000"
        sh(["ffmpeg", "-v", "error", "-y", "-i", ent, "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", sai])
        i, tp = medir(sai)
        print(f"  master: {i:.2f} LUFS, pico {tp:.2f} dBTP (ganho {ganho:.2f})")
        if abs(i - alvo) <= 0.1 and tp <= pico:
            break
        ganho += alvo - i
        if tp > pico:
            teto -= 0.3
    sh(["ffmpeg", "-v", "error", "-y", "-i", sai, "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "28", "-preset", "fast", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", f"{SAIDA}_previa.mp4"])


def capa():
    p = ler(PROPS)
    q = int(p["gancho"]["fim"] * FPS) - 3  # todas as linhas do gancho já na tela
    cmd = ["npx", "remotion", "still", "src/index.ts", "ReelHamburguer", os.path.join(AQUI, REV, (f"capa_{NOME}_{REV}.jpg" if VERSAO == "M" else f"capa_{NOME}_{REV}_{VERSAO}.jpg")), f"--frame={q}",
           f"--props={os.path.join(AQUI, PROPS)}", f"--public-dir={PUBLIC}", "--image-format=jpeg", "--jpeg-quality=92", "--log=warn"]
    if CHROME:
        cmd.append(f"--browser-executable={CHROME}")
    sh(cmd, cwd=REMOTION)


def quadros():
    p = ler(PROPS)
    vid = f"{SAIDA}.mp4"
    d = f"{REV}/qa_frames" if VERSAO == "M" else f"{REV}/qa_frames_{VERSAO}"
    os.makedirs(d, exist_ok=True)
    tmp = f"_tmp/qa_{VERSAO}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, c in enumerate(p["cenas"]):
        meio = (c["ini_q"] + c["fim_q"]) / 2 / FPS
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{meio:.3f}", "-i", vid, "-frames:v", "1", "-vf",
            f"scale=360:640,drawtext=text='{i + 1} {c['id']} {c['ini_q'] / FPS:.1f}s':x=8:y=8:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6", f"{tmp}/c{i:02d}.png"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c%02d.png", "-vf", "tile=9x3:padding=4", "-frames:v", "1", f"{d}/cenas.jpg"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", vid, "-vf", "fps=1,scale=216:384,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=10x7:padding=3",
        "-frames:v", "1", f"{d}/um_por_segundo.jpg"])


def conferir():
    """Medições do QA: formato, loudness, duração de cada cena, largura das legendas, cortes no quadro certo."""
    from fontTools.ttLib import TTFont
    p = ler(PROPS)
    vid = f"{SAIDA}.mp4"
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
    json.dump(out, open(f"_tmp/conferir_{VERSAO}.json", "w"), ensure_ascii=False, indent=1)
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
