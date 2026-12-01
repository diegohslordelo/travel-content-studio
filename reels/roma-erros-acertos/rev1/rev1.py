#!/usr/bin/env python3
"""Reel "3 erros que você não vai cometer em Roma" · REV1 (Narrado, padrão de edição de 19/11/2026).

Rode de dentro desta pasta:
    python3 rev1.py voz        # corta as 10 narrações na fala, junta na ordem do roteiro, loudness −16 LUFS
    python3 alinhar.py         # alinhamento forçado palavra a palavra (wav2vec2) → _tmp/palavras.json
    python3 rev1.py fotos      # fotos (9:16 ou cartão), fundos das animações e sons em _tmp/public
    python3 rev1.py props      # linha do tempo: palavras, cenas, gancho, legendas, sons e CTA → _tmp/props.json
    python3 rev1.py hdr        # trechos do acervo em HLG 10 bits, estabilizados, sem conversão de cor (hdr.py)
    python3 rev1.py base       # trilha de imagem HDR (acervo + preto onde a cena é só gráfico)
    python3 rev1.py render     # Remotion "Narrado", camada de gráficos com alfa (ProRes 4444) + voz e efeitos
    python3 rev1.py master     # composição HDR (BT.2408), áudio −14 LUFS / −1 dBTP, versão SDR e prévia
    python3 rev1.py qa         # quadros de conferência, folha de contato e capa (da versão SDR)
    python3 rev1.py tudo

Entradas: rev1.json (decisões), transcricao_large-v3.json (palavras com tempo) e os brutos em ../fonte/
(fora do git; cada arquivo tem o drive_id no rev1.json). Biblioteca padrão + numpy + Pillow, ffmpeg e Node.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.normpath(os.path.join(AQUI, "..", "fonte"))
TMP = os.path.join(AQUI, "_tmp")
PUBLIC = os.path.join(TMP, "public")
REMOTION = os.path.normpath(os.path.join(AQUI, "..", "..", "..", "design-system", "remotion"))
SONS = os.path.normpath(os.path.join(AQUI, "..", "..", "..", "design-system", "sons"))
SAIDA_BRUTA = os.path.join(TMP, "reel_sem_master.mp4")
SAIDA = os.path.join(AQUI, "reel_roma-erros-acertos_rev1_hdr.mp4")
SAIDA_SDR = os.path.join(AQUI, "reel_roma-erros-acertos_rev1_sdr.mp4")
PREVIA = os.path.join(AQUI, "reel_roma-erros-acertos_rev1_previa.mp4")
CAPA = os.path.join(AQUI, "capa_roma-erros-acertos_rev1.jpg")
CHROME = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"

# HLG (iPhone, BT.2020) → SDR BT.709, sem ajuste criativo (mesma receita do madrid-show/rev1 e de FORMATOS_REELS 8.3).
TONEMAP = (
    "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv"
)
ALCA_CHICOTE = 0.1  # s de mídia de cada lado do corte do Chicote


def sh(cmd, capturar=False):
    txt = " ".join(cmd)
    print("  $", txt if len(txt) < 220 else txt[:220] + " …")
    r = subprocess.run(cmd, capture_output=capturar, text=True)
    if r.returncode != 0:
        if capturar:
            print(r.stdout[-2000:], r.stderr[-4000:])
        sys.exit(f"falhou: {cmd[0]}")
    return r


def carregar():
    with open(os.path.join(AQUI, "rev1.json"), encoding="utf-8") as f:
        return json.load(f)


def lufs(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return float(m[-1]), (float(p[-1]) if p else None)


def _biquad(x, b, a):
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, v in enumerate(x):
        o = b[0] * v + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        x2, x1, y2, y1 = x1, v, y1, o
        y[i] = o
    return y


def nivel_50ms(arq):
    """Loudness de evento: K-ponderada (BS.1770, 48 kHz) na janela de 50 ms mais alta, em LUFS.
    Mesma medida de design-system/sons/README.md e de REFERENCIA_EDICAO_FORMATOS 4.1 (volume relativo à voz)."""
    import numpy as np

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64).tolist()
    k = _biquad(x, [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
    k = np.array(_biquad(k, [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]))
    n = 2400
    ms = np.convolve(k ** 2, np.ones(n) / n, mode="valid") if len(k) >= n else np.array([np.mean(k ** 2)])
    return float(-0.691 + 10 * np.log10(ms.max() + 1e-20))


def pico_s(arq):
    """Instante (s) de maior energia (janela de 20 ms) do arquivo."""
    import numpy as np

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    w = 960
    n = len(a) // w
    e = (a[: n * w].reshape(n, w) ** 2).mean(axis=1)
    return float(e.argmax() * w / 48000 + w / 96000)


def norm(w):
    w = unicodedata.normalize("NFC", w)
    return re.sub(r"[^\w]", "", w.lower())


# ------------------------------------------------------------------ voz


def voz():
    d = carregar()
    v = d["voz"]
    os.makedirs(PUBLIC, exist_ok=True)
    pedacos = []
    for b in v["ordem"]:
        bl = v["blocos"][b]
        src = os.path.join(FONTE, bl["arquivo"])
        if not os.path.exists(src):
            sys.exit(f"falta {src}: curl -L -o '{src}' 'https://drive.usercontent.google.com/download?id={bl['drive_id']}&export=download&confirm=t'")
        a, e = bl["fala"]
        i, o = a - v["folga_inicio_s"], e + v["folga_fim_s"]
        arq = os.path.join(TMP, f"voz_{b}.wav")
        # fade de 6 ms nas bordas: sem estalo na emenda; a fala inteira fica (nenhuma palavra sai)
        sh(["ffmpeg", "-v", "error", "-y", "-i", src, "-af",
            f"atrim={i:.4f}:{o:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={o - i - 0.006:.4f}:d=0.006",
            "-ac", "1", "-ar", "48000", "-c:a", "pcm_s24le", arq])
        pedacos.append(arq)
    lista = os.path.join(TMP, "voz_lista.txt")
    with open(lista, "w") as f:
        f.writelines(f"file '{p}'\n" for p in pedacos)
    bruta = os.path.join(TMP, "voz_junta.wav")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", bruta])
    l, _ = lufs(bruta)
    ganho = v["lufs_alvo"] - l
    sh(["ffmpeg", "-v", "error", "-y", "-i", bruta, "-af", f"volume={ganho:.2f}dB,alimiter=limit=0.89:attack=1:release=50:level=false",
        "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", os.path.join(PUBLIC, "voz.wav")])
    print(f"voz: {l:.1f} LUFS → {lufs(os.path.join(PUBLIC, 'voz.wav'))[0]:.1f} LUFS (ganho {ganho:+.1f} dB)")


# ------------------------------------------------------------------ linha do tempo


def linha_do_tempo(d, usar_alinhamento=True):
    """Palavras com tempo na linha do tempo do Reel (s) e início/fim de cada bloco.
    Com _tmp/palavras.json (alinhar.py, wav2vec2), os tempos das palavras vêm do alinhamento forçado; senão, do Whisper."""
    with open(os.path.join(AQUI, "transcricao_large-v3.json"), encoding="utf-8") as f:
        tr = json.load(f)
    v = d["voz"]
    t = 0.0
    blocos, palavras = {}, []
    corr = {(c["bloco"], c["palavra"]): c["texto"] for c in d["correcoes_legenda"]}
    for b in v["ordem"]:
        a, e = v["blocos"][b]["fala"]
        i, o = a - v["folga_inicio_s"], e + v["folga_fim_s"]
        ws = tr[f"wav16/bloco{b}.wav"]
        lst = []
        ant = None
        for k, w in enumerate(ws):
            s = w["s"] if k else max(w["s"], a)  # o Whisper adianta a 1ª palavra: começa na fala medida
            s = max(s, (ant + 0.08) if ant is not None else s)
            ant = s
            texto = corr.get((b, w["w"].strip(".,")), None)
            if texto:
                texto = texto + w["w"][len(w["w"].rstrip(".,")):]
            lst.append({"t": texto or w["w"], "chave": norm(w["w"]), "ini": t + s - i, "fim": t + w["e"] - i, "bloco": b})
        for k in range(len(lst) - 1):
            lst[k]["fim"] = max(lst[k]["fim"], lst[k]["ini"] + 0.06)
        blocos[b] = (t, t + o - i, lst)
        palavras += lst
        t += o - i
    arq_al = os.path.join(TMP, "palavras.json")
    if usar_alinhamento and os.path.exists(arq_al):
        with open(arq_al, encoding="utf-8") as f:
            al = json.load(f)
        for b in v["ordem"]:
            ab = [x for x in al if x["bloco"] == b]
            lst = blocos[b][2]
            if len(ab) != len(lst):
                sys.exit(f"alinhamento do bloco {b} não bate com a transcrição ({len(ab)} × {len(lst)})")
            for w, x in zip(lst, ab):
                if x["fim"] > x["ini"]:
                    w["ini"], w["fim"] = x["ini"], x["fim"]
    return blocos, palavras, t


def ancora(blocos, ref, d, cta_ini=None, palavra_exata=False):
    """'b02:lá' = início da 1ª palavra 'lá' do bloco 02 (um quadro antes, para o corte cair na palavra);
    'b01:na#2' = 2ª ocorrência; 'b02:^' = início do bloco."""
    if ref == "cta:placa":
        return cta_ini + d["cta"]["placa_atraso_s"]
    b, p = ref.split(":", 1)
    b = b[1:]
    ini, _, lst = blocos[b]
    if p == "^":
        return ini
    n = 1
    if "#" in p:
        p, n = p.split("#")
        n = int(n)
    alvo = norm(p)
    achadas = [w for w in lst if w["chave"] == alvo]
    if len(achadas) < n:
        sys.exit(f"âncora não encontrada: {ref}")
    t = achadas[n - 1]["ini"]
    return t if palavra_exata else max(ini, t - d["corte_antes_da_palavra_s"])


# ------------------------------------------------------------------ mídia


def tremor_px(arq):
    """Tremor (px, na escala 1080) = desvio-padrão do movimento global quadro a quadro menos a sua média móvel de 0,5 s
    (o que sobra depois de tirar a panorâmica intencional). Correlação de fase em 270 × 480, tons de cinza."""
    import numpy as np

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-vf", "scale=270:480,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 480, 270).astype(np.float32)
    if len(fr) < 4:
        return 0.0
    jan = np.outer(np.hanning(480), np.hanning(270))
    F = [np.fft.fft2((f - f.mean()) * jan) for f in fr]
    mv = []
    for a, b in zip(F[:-1], F[1:]):
        r = a * np.conj(b)
        r /= np.abs(r) + 1e-9
        c = np.abs(np.fft.ifft2(r))
        y, x = np.unravel_index(c.argmax(), c.shape)
        if y > 240:
            y -= 480
        if x > 135:
            x -= 270
        mv.append((x, y))
    mv = np.array(mv, dtype=np.float32) * 4  # → escala 1080
    k = 15
    lis = np.vstack([np.convolve(mv[:, i], np.ones(k) / k, mode="same") for i in range(2)]).T
    res = mv - lis
    return float(np.sqrt((res ** 2).sum(axis=1).mean()))


def preparar_video(fonte, src, dur, antes, depois, saida, estabilizar=True):
    arq_in = os.path.join(FONTE, fonte["arquivo"])
    base = os.path.join(TMP, "estab", os.path.basename(saida).replace(".mp4", ""))
    os.makedirs(os.path.dirname(base), exist_ok=True)
    n = round((dur + antes + depois) * 30)
    sdr = base + "_sdr.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, src - antes):.4f}", "-i", arq_in,
        "-vf", f"{TONEMAP},scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1", "-frames:v", str(n), "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "10", "-g", "15", sdr])
    antes_px = tremor_px(sdr)
    if estabilizar:
        trf = base + ".trf"
        sh(["ffmpeg", "-v", "error", "-y", "-i", sdr, "-vf", f"vidstabdetect=shakiness=6:accuracy=15:result={trf}", "-f", "null", "-"])
        sh(["ffmpeg", "-v", "error", "-y", "-i", sdr, "-vf",
            f"vidstabtransform=input={trf}:smoothing=20:optzoom=1:interpol=bicubic,scale=1080:1920:flags=lanczos,format=yuv420p,setsar=1",
            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-g", "15", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", saida])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-i", sdr, "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-g", "15", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", saida])
    depois_px = tremor_px(saida)
    return antes_px, depois_px


def preparar_foto(src, saida, larg=1404, alt=2496, foco_x=0.5, foco_y=0.5, girar=0, cartao=False):
    """Recorte 9:16 (cover) em 1,3× a tela, para o Ken Burns não perder nitidez; no modo cartão, a foto inteira.
    Sem mexer na cor. `girar` (graus, anti-horário) corrige arquivo salvo deitado."""
    from PIL import Image, ImageOps

    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if girar:
        im = im.rotate(girar, expand=True)
    if cartao:
        w, h = im.size
        im.resize((1600, round(1600 * h / w)), Image.LANCZOS).save(saida, quality=94)
        return
    w, h = im.size
    if w / h > larg / alt:
        nw = round(h * larg / alt)
        x0 = round((w - nw) * foco_x)
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = round(w * alt / larg)
        y0 = round((h - nh) * foco_y)
        im = im.crop((0, y0, w, y0 + nh))
    im.resize((larg, alt), Image.LANCZOS).save(saida, quality=94)


def fundos():
    """Só as imagens de fundo das animações (sem refazer as cenas)."""
    d = carregar()
    blocos, _, total = linha_do_tempo(d)
    cenas = d["cenas"]
    tempos = [ancora(blocos, c["em"], d) for c in cenas] + [total + d["cauda_cta_s"]]
    for k, c in enumerate(cenas):
        fv = c.get("fundo")
        if not fv:
            continue
        dur = tempos[k + 1] - tempos[k]
        if "video" in fv:
            preparar_video(d["fontes_video"][fv["video"]], fv["src"], dur, 0.0, 0.0, os.path.join(PUBLIC, f"fundo_{c['id']}.mp4"))
        else:
            f = d["fontes_foto"][fv["foto"]]
            preparar_foto(os.path.join(FONTE, f["arquivo"]), os.path.join(PUBLIC, f"fundo_{c['id']}.jpg"), girar=f.get("girar", 0))
        print(f"fundo {c['id']}: {fv}")


def midia(so_fotos=False):
    d = carregar()
    os.makedirs(PUBLIC, exist_ok=True)
    blocos, _, total = linha_do_tempo(d)
    cenas = d["cenas"]
    tempos = [ancora(blocos, c["em"], d) for c in cenas]
    fim_total = total + d["cauda_cta_s"]
    medidas = {}
    for k, c in enumerate(cenas):
        ini = tempos[k]
        fim = tempos[k + 1] if k + 1 < len(cenas) else fim_total
        dur = fim - ini
        if c["tipo"] == "video" and not so_fotos:
            antes = ALCA_CHICOTE if c.get("entrada") == "chicote" else 0.0
            depois = ALCA_CHICOTE if c.get("saida") == "chicote" else 0.0
            saida = os.path.join(PUBLIC, f"cena_{c['id']}.mp4")
            a, b = preparar_video(d["fontes_video"][c["fonte"]], c["src"], dur, antes, depois, saida, c.get("estabilizar", True))
            medidas[c["id"]] = {"fonte": c["fonte"], "src": c["src"], "dur": round(dur, 3), "tremor_antes_px": round(a, 2), "tremor_depois_px": round(b, 2)}
            print(f"cena {c['id']}: {dur:.2f} s · tremor {a:.2f} → {b:.2f} px")
        if c.get("fundo") and not so_fotos and "video" in c["fundo"]:
            fv = c["fundo"]
            preparar_video(d["fontes_video"][fv["video"]], fv["src"], dur, 0.0, 0.0, os.path.join(PUBLIC, f"fundo_{c['id']}.mp4"))
        if c.get("fundo") and "foto" in c["fundo"]:
            f = d["fontes_foto"][c["fundo"]["foto"]]
            preparar_foto(os.path.join(FONTE, f["arquivo"]), os.path.join(PUBLIC, f"fundo_{c['id']}.jpg"), girar=f.get("girar", 0))
        if c["tipo"] == "foto":
            f = d["fontes_foto"][c["fonte"]]
            src = os.path.join(FONTE, f["arquivo"])
            if not os.path.exists(src):
                print(f"AVISO: falta a foto {src} ({f['pagina']})")
                continue
            fx, fy = c.get("recorte", [0.5, 0.5])
            preparar_foto(src, os.path.join(PUBLIC, f"cena_{c['id']}.jpg"), foco_x=fx, foco_y=fy, girar=f.get("girar", 0), cartao=c.get("cartao", False))
            medidas[c["id"]] = {"fonte": c["fonte"], "dur": round(dur, 3)}
    # sons
    for s in d["sons"]:
        origem = os.path.join(SONS, s["arquivo"])
        shutil.copy(origem, os.path.join(PUBLIC, os.path.basename(s["arquivo"])))
    if so_fotos:
        return
    with open(os.path.join(TMP, "medidas_cenas.json"), "w") as f:
        json.dump(medidas, f, indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ props


_INTER = None


def largura_inter(txt, tam=66):
    """Largura do texto em Inter 800 (avanço dos glifos, fontTools), como nos Reels da Disney e de Roma."""
    global _INTER
    if _INTER is None:
        from fontTools.ttLib import TTFont

        f = TTFont(os.path.join(REMOTION, "node_modules/@fontsource/inter/files/inter-latin-800-normal.woff2"))
        _INTER = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hm, upm = _INTER
    return sum(hm[cmap.get(ord(c), cmap[ord("?")])][0] for c in txt) / upm * tam


def agrupar_legenda(ws, max_pal, max_car):
    """Grupos de 1 a max_pal palavras, ≤ max_car caracteres, 1 linha. Custo mínimo por frase (FORMATOS_REELS 6):
    penaliza grupo longe de ~20 caracteres, grupo que termina em palavra funcional e grupo que atravessa pontuação."""
    funcionais = {"de", "do", "da", "dos", "das", "o", "a", "os", "as", "e", "que", "em", "no", "na", "nos", "nas", "um", "uma",
                  "pra", "para", "por", "com", "se", "eu", "você", "nós", "ou", "mais", "muito", "lá", "tem", "foi", "nossa", "nosso", "pois", "mas", "é"}
    n = len(ws)
    # fronteiras que não devem ser cortadas: número + unidade e nomes/expressões fixas
    fixas = [("piazza", "del", "popolo"), ("piazza", "navona"), ("são", "pedro"), ("capela", "sistina"), ("praça", "garibaldi"),
             ("terraço", "pincio"), ("final", "de", "tarde"), ("museu", "do", "vaticano"), ("basílica", "de", "são", "pedro"),
             ("dois", "andares"), ("bom", "vinho"), ("roma", "inteira"), ("lá", "de", "cima"), ("a", "gente"), ("site", "oficial"),
             ("tamanho", "real"), ("muito", "caro"), ("outras", "plataformas"), ("lá", "embaixo")]
    chaves = [norm(w["t"]) for w in ws]
    colada = [False] * n  # colada[k]: não cortar entre k e k+1
    for k in range(n - 1):
        if re.fullmatch(r"\d+", chaves[k]):
            colada[k] = True
    for f in fixas:
        for k in range(n - len(f) + 1):
            if tuple(chaves[k:k + len(f)]) == f:
                for j in range(k, k + len(f) - 1):
                    colada[j] = True
    INF = float("inf")
    custo = [INF] * (n + 1)
    corte = [0] * (n + 1)
    custo[0] = 0
    for j in range(1, n + 1):
        for i in range(max(0, j - max_pal), j):
            g = ws[i:j]
            txt = " ".join(w["t"] for w in g)
            if largura_inter(txt) > max_car and j - i > 1:
                continue
            c = (len(txt) - 20) ** 2 / 40
            if norm(g[-1]["t"]) in funcionais and j < n:
                c += 45
            if any(re.search(r"[.,!?]$", w["t"]) for w in g[:-1]):
                c += 60
            if j - i == 1 and len(txt) < 6:
                c += 12
            if j < n and colada[j - 1]:
                c += 90
            if custo[i] + c < custo[j]:
                custo[j] = custo[i] + c
                corte[j] = i
    grupos = []
    j = n
    while j > 0:
        i = corte[j]
        grupos.append(ws[i:j])
        j = i
    return grupos[::-1]


def props():
    d = carregar()
    blocos, palavras, total = linha_do_tempo(d)
    ms = lambda s: round(s * 1000)
    fim_total = total + d["cauda_cta_s"]
    cenas_in = d["cenas"]
    tempos = [ancora(blocos, c["em"], d) for c in cenas_in]
    cenas = []
    for k, c in enumerate(cenas_in):
        ini = tempos[k]
        fim = tempos[k + 1] if k + 1 < len(cenas_in) else fim_total
        x = {"id": c["id"], "tipo": c["tipo"], "ini": ms(ini), "fim": ms(fim)}
        if c["tipo"] == "video":
            x["arquivo"] = f"cena_{c['id']}.mp4"
        if c["tipo"] == "foto":
            x["arquivo"] = f"cena_{c['id']}.jpg"
        if c.get("entrada") == "chicote":
            x["alcaAntes"] = ms(ALCA_CHICOTE)
        if c.get("saida") == "chicote":
            x["alcaDepois"] = ms(ALCA_CHICOTE)
        if c.get("fundo"):
            ext = "mp4" if "video" in c["fundo"] else "jpg"
            x["params"] = dict(c.get("params", {}), fundo=f"fundo_{c['id']}.{ext}", veu=d["fundo_animacao"]["veu"])
        if c.get("cartao"):
            from PIL import Image

            w, h = Image.open(os.path.join(PUBLIC, f"cena_{c['id']}.jpg")).size
            x["params"] = {"cartao": True, "proporcao": round(w / h, 4)}
        for chave in ("zoom", "foco", "entrada", "saida", "anim", "params"):
            if chave in c and not (chave == "params" and "params" in x):
                x[chave] = c[chave]
        if "beats" in c:
            x["beats"] = {kk: ms(ancora(blocos, vv, d, palavra_exata=True) - ini) for kk, vv in c["beats"].items()}
        cenas.append(x)
    trans = [{"tipo": t["tipo"], "em": ms(ancora(blocos, t["em"], d))} for t in d["transicoes"]]
    gancho = []
    for g in d["gancho"]:
        gancho.append({
            "ini": ms(ancora(blocos, g["ini"], d)) if g["ini"] != "b09:^" else 0,
            "fim": ms(ancora(blocos, g["fim"], d)),
            "topo": g["topo"],
            "linhas": [{"texto": l["texto"], "em": ms(ancora(blocos, l["em"], d, palavra_exata=True) - 0.04), "tam": l["tam"], "destaque": l.get("destaque", False)} for l in g["linhas"]],
        })
    # legenda do formato: blocos do meio (sem o gancho e sem o CTA)
    meio = [w for w in palavras if w["bloco"] not in ("09", "10")]
    L = d["legenda"]
    grupos = []
    for b in d["voz"]["ordem"]:
        ws = [w for w in meio if w["bloco"] == b]
        if not ws:
            continue
        for g in agrupar_legenda(ws, L["max_palavras"], L["max_largura_px"]):
            grupos.append({"ini": ms(g[0]["ini"] - 0.05), "fim": ms(g[-1]["fim"]), "palavras": [{"t": w["t"], "ini": ms(w["ini"]), "fim": ms(w["fim"])} for w in g]})
    # como na Disney: o grupo fica até o próximo começar (se a pausa for < 0,6 s); senão, até 0,3 s depois da última palavra
    for k, a in enumerate(grupos):
        prox = grupos[k + 1]["ini"] if k + 1 < len(grupos) else None
        a["fim"] = prox if prox is not None and prox - a["fim"] < 600 else a["fim"] + 300
    # sons
    voz_lufs, _ = lufs(os.path.join(PUBLIC, "voz.wav"))
    cta_ini = ancora(blocos, d["cta"]["em"], d)
    sons = []
    for s in d["sons"]:
        arq = os.path.join(PUBLIC, os.path.basename(s["arquivo"]))
        t = ancora(blocos, s["em"], d, cta_ini=cta_ini, palavra_exata=True) + s.get("desloc_s", 0.0)
        if s["alinhar"] == "pico":
            t -= s.get("pico_s", pico_s(arq))
        ganho_db = voz_lufs + s["rel_db"] - nivel_50ms(arq)
        if ganho_db > 0:
            amplificado = arq.replace(".wav", f"_{abs(round(ganho_db * 10))}.wav")
            sh(["ffmpeg", "-v", "error", "-y", "-i", arq, "-af", f"volume={ganho_db:.2f}dB,alimiter=limit=0.95:level=false", amplificado])
            nome, vol = os.path.basename(amplificado), 1.0
        else:
            nome, vol = os.path.basename(arq), round(10 ** (ganho_db / 20), 4)
        sons.append({"arquivo": nome, "em": ms(t), "volume": vol})
        print(f"som {os.path.basename(arq)} em {t:.2f} s, {s['rel_db']} dB da voz → ganho {ganho_db:+.1f} dB")
    # CTA (DS V2)
    c = d["cta"]
    leg_ds = []
    refs = c["legenda_ds"]
    for k, (ref, texto) in enumerate(refs):
        ini = ancora(blocos, ref, d, palavra_exata=True)
        fim = ancora(blocos, refs[k + 1][0], d, palavra_exata=True) if k + 1 < len(refs) else blocos["10"][1] + 0.4
        n_pal = len(texto.split())
        ws10 = [w for w in blocos["10"][2] if w["ini"] >= ini - 0.01][:n_pal]
        leg_ds.append({"texto": texto, "ini": ms(ini), "fim": ms(fim), "palavras": [ms(w["ini"]) for w in ws10]})
    p = {
        "duracaoMs": ms(fim_total),
        "voz": "voz.wav",
        "sons": sons,
        "cenas": cenas,
        "transicoes": trans,
        "gancho": gancho,
        "legendas": grupos,
        "legendaY": L["y"],
        "camada": "graficos",
        "cta": {"ini": ms(cta_ini), "placaEm": ms(cta_ini + c["placa_atraso_s"]), "rotulo": c["rotulo"], "destino": c["destino"], "legendaDS": leg_ds},
    }
    with open(os.path.join(TMP, "props.json"), "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=1)
    print(f"props: {len(cenas)} cenas, {len(grupos)} grupos de legenda, {len(sons)} sons, duração {fim_total:.2f} s")


# ------------------------------------------------------------------ render, master, qa


# ------------------------------------------------------------------ HDR: filmagens fiéis ao original


def q30(ms):
    return round(ms * 30 / 1000)


def hdr_cenas():
    """Trechos do acervo em HLG 10 bits (hdr.py): cenas de vídeo e vídeos de fundo das animações, com o número exato de
    quadros que a cena ocupa no Remotion. Sem conversão de cor."""
    import hdr

    d = carregar()
    with open(os.path.join(TMP, "props.json"), encoding="utf-8") as f:
        p = json.load(f)
    pasta = os.path.join(TMP, "hdr")
    os.makedirs(pasta, exist_ok=True)
    por_id = {c["id"]: c for c in d["cenas"]}
    medidas = {}
    arq_m = os.path.join(TMP, "medidas_hdr.json")
    medidas_antes = json.load(open(arq_m)) if os.path.exists(arq_m) else {}
    for c in p["cenas"]:
        cj = por_id[c["id"]]
        n = q30(c["fim"]) - q30(c["ini"])
        if c["tipo"] == "video":
            fv, src = cj["fonte"], cj["src"]
        elif cj.get("fundo", {}).get("video"):
            fv, src = cj["fundo"]["video"], cj["fundo"]["src"]
        else:
            continue
        arq = os.path.join(FONTE, d["fontes_video"][fv]["arquivo"])
        zoom = (round(0.32 * 30), 1.9) if cj.get("saida") == "mergulho" else None
        saida = os.path.join(pasta, f"{c['id']}.mov")
        if os.path.exists(saida) and os.environ.get("REFAZER") != "1" and c["id"] in medidas_antes:
            medidas[c["id"]] = medidas_antes[c["id"]]
            continue
        ta, td = hdr.trecho_hlg(arq, src, n, saida, zoom_fim=zoom, foco=tuple(cj.get("foco", [0.5, 0.5])))
        medidas[c["id"]] = {"fonte": fv, "src": src, "quadros": n, "tremor_antes_px": round(ta, 2), "tremor_depois_px": round(td, 2)}
        print(f"HDR {c['id']}: {fv} {src:.2f} s, {n} quadros · tremor {ta:.2f} → {td:.2f} px", flush=True)
        with open(arq_m, "w") as f:
            json.dump({**medidas_antes, **medidas}, f, indent=1, ensure_ascii=False)
    with open(os.path.join(TMP, "medidas_hdr.json"), "w") as f:
        json.dump(medidas, f, indent=1, ensure_ascii=False)


def base_hdr():
    """A trilha de imagem HDR: os trechos do acervo no lugar das suas cenas e preto nas cenas que são só gráfico/foto."""
    import hdr

    with open(os.path.join(TMP, "props.json"), encoding="utf-8") as f:
        p = json.load(f)
    pasta = os.path.join(TMP, "hdr")
    partes = []
    for c in p["cenas"]:
        n = q30(c["fim"]) - q30(c["ini"])
        arq = os.path.join(pasta, f"{c['id']}.mov")
        if not os.path.exists(arq):
            arq = os.path.join(pasta, f"preto_{n}.mov")
            if not os.path.exists(arq):
                hdr.preto_hlg(n, arq)
        partes.append(arq)
    total = q30(p["duracaoMs"])
    soma = sum(q30(c["fim"]) - q30(c["ini"]) for c in p["cenas"])
    if soma != total:
        sys.exit(f"base HDR: {soma} quadros nas cenas × {total} na composição")
    hdr.juntar(partes, os.path.join(TMP, "base_hdr.mov"))
    print(f"base HDR: {len(partes)} partes, {total} quadros")


def render(extra=None):
    """Camada de gráficos (legenda, gancho, fotos, animações, CTA) com alfa, sem os vídeos do acervo, + voz e efeitos."""
    cmd = ["npx", "remotion", "render", "src/index.ts", "Narrado", os.path.join(TMP, "graficos.mov"),
           f"--props={os.path.join(TMP, 'props.json')}", f"--public-dir={PUBLIC}",
           f"--browser-executable={CHROME}", "--codec=prores", "--prores-profile=4444", "--image-format=png",
           "--pixel-format=yuva444p10le", "--concurrency=4"]
    if extra:
        cmd += extra
    print("  $", " ".join(cmd))
    r = subprocess.run(cmd, cwd=REMOTION)
    if r.returncode != 0:
        sys.exit("render falhou")


def master():
    """Compõe a camada de gráficos sobre a base HDR (BT.2408) e masteriza o áudio: −14 LUFS, pico ≤ −1 dBTP (DS V2, 4.6)."""
    import hdr

    graf = os.path.join(TMP, "graficos.mov")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", graf, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rfind("{"):])
    af = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    hdr.compor(os.path.join(TMP, "base_hdr.mov"), graf, af, SAIDA)
    l, pk = lufs(SAIDA)
    print(f"master HDR: {l:.1f} LUFS, pico {pk} dBFS → {SAIDA}")
    # versão SDR (para tela comum e para conferir): filmagem com a conversão técnica do Reel de Roma (Reinhard, npl 203) e os
    # gráficos por cima já em SDR (sem ida e volta pelo HLG, que acinzentaria o branco das letras)
    fc = (f"[0:v]{hdr.HLG_PARA_SDR},format=yuv420p[b];[1:v]format=yuva444p10le[g];"
          "[b][g]overlay=format=yuv420:alpha=straight:eof_action=pass,format=yuv420p[v]")
    sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(TMP, "base_hdr.mov"), "-i", graf, "-i", SAIDA, "-filter_complex", fc,
        "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", SAIDA_SDR])
    sh(["ffmpeg", "-v", "error", "-y", "-i", SAIDA_SDR, "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "28", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", PREVIA])


def qa():
    pasta = os.path.join(AQUI, "qa_frames")
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(TMP, "props.json"), encoding="utf-8") as f:
        p = json.load(f)
    tempos = [(c["id"], (c["ini"] + min(c["fim"], c["ini"] + 1500)) / 2000) for c in p["cenas"]]
    for nome, t in tempos:
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", SAIDA_SDR, "-frames:v", "1", "-vf", "scale=540:960", os.path.join(pasta, f"{nome}.jpg")])
    from PIL import Image, ImageDraw

    col, w, h = 8, 270, 480
    lin = math.ceil(len(tempos) / col)
    folha = Image.new("RGB", (col * w, lin * (h + 24)), "white")
    dr = ImageDraw.Draw(folha)
    for k, (n, t) in enumerate(tempos):
        x, y = (k % col) * w, (k // col) * (h + 24)
        folha.paste(Image.open(os.path.join(pasta, f"{n}.jpg")).resize((w, h)), (x, y + 24))
        dr.text((x + 4, y + 5), f"{n} · {t:.1f}s", fill="black")
    folha.save(os.path.join(pasta, "folha_de_contato.jpg"), quality=88)
    fim_gancho = p["gancho"][0]["fim"] / 1000 - 0.2
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{fim_gancho:.3f}", "-i", SAIDA_SDR, "-frames:v", "1", "-q:v", "2", CAPA])
    print("qa: quadros em qa_frames/, capa", CAPA)


if __name__ == "__main__":
    etapa = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    os.makedirs(TMP, exist_ok=True)
    if etapa in ("voz", "tudo"):
        voz()
    if etapa in ("fotos", "tudo"):
        midia(so_fotos=True)
    if etapa in ("props", "tudo"):
        props()
    if etapa in ("hdr", "tudo"):
        hdr_cenas()
    if etapa in ("base", "tudo"):
        base_hdr()
    if etapa in ("render", "tudo"):
        render(sys.argv[2:] if etapa == "render" else None)
    if etapa in ("master", "tudo"):
        master()
    if etapa in ("qa", "tudo"):
        qa()
