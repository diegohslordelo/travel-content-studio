"""Reel do Muse gestor de viagens: monta as duas versões a partir de edicao.json, cenas.json e _tmp/palavras.json.
Uso (de dentro de reels/muse-gestor/):
  python3 scripts/reel.py props      # tempos das cenas (ancorados nas palavras), legendas, títulos → _tmp/props_<versão>.json
  python3 scripts/reel.py telas      # trechos da gravação de tela de cada cena → public/tela/<id>.mp4 (1080 × 2348, mudo)
  python3 scripts/reel.py sons       # voz tratada + keen + efeito do logo + clack → _tmp/mix.wav (−14 LUFS, ≤ −1 dBTP)
  python3 scripts/reel.py render     # Remotion (ReelMuse) das duas versões + áudio → rev1/
  python3 scripts/reel.py quadros    # folhas de conferência (1 quadro por cena e 1 por segundo) → rev1/qa_frames/
  python3 scripts/reel.py conferir   # relatório medido → _tmp/conferir.json
Versões: 'exata' (o plano à risca: corte 01 com o produto em tela cheia) e 'gancho_dividido' (corte 01 em tela dividida)."""
import json, math, os, re, subprocess, sys
import numpy as np

REV = "rev1"
VERSOES = {"exata": {"01": None}, "gancho_dividido": {"01": "dividida"}}
NOMES = {"exata": f"reel_muse-gestor_{REV}_exata", "gancho_dividido": f"reel_muse-gestor_{REV}_gancho-dividido"}
FUNCIONAIS = {"a", "o", "as", "os", "de", "do", "da", "dos", "das", "e", "que", "com", "no", "na", "em", "um", "uma", "para",
              "pro", "pra", "se", "te", "seu", "sua", "meu", "por", "ao", "à", "sem", "eu", "ele", "não", "estava"}
REMOTION = "../../design-system/remotion"

ed = json.load(open("edicao.json"))
cn = json.load(open("cenas.json"))
FPS = ed["fps"]


def palavras():
    return json.load(open("_tmp/palavras.json"))


def limpa(w):
    return re.sub(r"[^\wà-úÀ-Ú-]", "", w).lower()


def ancora(spec, pal):
    """'T3:e#2' → início (s, tempo do Reel) da 2ª palavra 'e' da tomada T3."""
    tk, w = spec.split(":")
    n = 1
    if "#" in w:
        w, n = w.split("#"); n = int(n)
    ws = [p for p in pal if p["fala"] == tk and limpa(p["texto"]) == limpa(w)]
    if len(ws) < n:
        sys.exit(f"âncora não encontrada: {spec}")
    return ws[n - 1]["ini"]


def grupos_legenda(pal):
    """Quebra por custo mínimo (FORMATOS_REELS.md, 6): 1–4 palavras, ~≤24 caracteres, sem terminar em palavra funcional,
    ponto final e interrogação sempre fecham o grupo."""
    mx_c, mx_p = cn["legenda"]["max_chars"], cn["legenda"]["max_palavras"]
    saida = []
    for tk in ed["tomadas"]:
        ws = [p for p in pal if p["fala"] == tk["id"]]
        n = len(ws)
        best = [0.0] + [math.inf] * n
        prev = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(max(0, j - mx_p), j):
                g = ws[i:j]
                txt = " ".join(x["texto"] for x in g)
                if any(re.search(r"[.?!]$", x["texto"]) for x in g[:-1]):
                    continue  # fim de frase no meio do grupo
                ch = len(txt.rstrip(".,"))
                if ch > mx_c and len(g) > 1:
                    continue
                c = (ch - 17) ** 2 / 30
                ult = limpa(g[-1]["texto"])
                if ult in FUNCIONAIS and not re.search(r"[.,?!]$", g[-1]["texto"]):
                    c += 14
                if re.search(r"[,]$", g[-1]["texto"]):
                    c -= 3
                if any(re.search(r",$", x["texto"]) for x in g[:-1]):
                    c += 5
                if len(g) == 1 and not re.search(r"[.?!]$", g[-1]["texto"]):
                    c += 6
                if best[i] + c < best[j]:
                    best[j], prev[j] = best[i] + c, i
        cortes, j = [], n
        while j > 0:
            cortes.append((prev[j], j)); j = prev[j]
        for i, j in reversed(cortes):
            saida.append(ws[i:j])
    gs = []
    for k, g in enumerate(saida):
        ini = max(0.0, g[0]["ini"] - 0.05)
        gs.append({"p": [{"t": re.sub(r"[.,]$", "", x["texto"]), "i": x["ini"], "f": x["fim"]} for x in g], "ini": ini,
                   "fim": g[-1]["fim"] + 0.35})
    for a, b in zip(gs, gs[1:]):
        a["fim"] = b["ini"] if b["ini"] - a["fim"] < 0.6 else a["fim"]
        a["fim"] = min(a["fim"], b["ini"])
    return gs


def props():
    pal = palavras()
    tre = json.load(open("_tmp/trechos.json"))
    fim_voz = tre[-1]["reel0"] + tre[-1]["dur"]
    fim = fim_voz + cn["fim_hold"]
    cenas = cn["cenas"]
    inis = [0.0] + [ancora(c["ancora"], pal) - cn["antes"] for c in cenas[1:]]
    qs = [round(t * FPS) for t in inis] + [round(fim * FPS)]
    ruins = [cenas[k]["id"] for k in range(len(cenas)) if qs[k + 1] - qs[k] < 15]
    if ruins:
        sys.exit(f"cenas fora de ordem ou com menos de 0,5 s: {ruins} (confira as âncoras em cenas.json)")
    for k, c in enumerate(cenas):
        d = (qs[k + 1] - qs[k]) / FPS
        if c["layout"] == "diego" and d < 2.0:  # FORMATOS_REELS.md, 4 e regra do Diego: rosto em tela cheia ≥ 2 s
            sys.exit(f"cena {c['id']} (Diego em tela cheia) com {d:.2f} s: mínimo 2 s")
        if c["layout"] in ("dividida", "cheia") and d > 5.0:  # plano de corte: nenhum plano do produto parado > 5 s
            sys.exit(f"cena {c['id']} (produto) com {d:.2f} s: máximo 5 s")
    legendas = grupos_legenda(pal)
    for v, troca in VERSOES.items():
        out = []
        for k, c in enumerate(cenas):
            jan = c.get("janela_y", 0)
            if isinstance(jan, dict):
                j = {"de": jan["de"], "para": jan["para"], "t0": jan["t0"], "t1": jan["t1"]}
            else:
                j = {"de": jan, "para": jan, "t0": 0, "t1": 1}
            lay = troca.get(c["id"]) or c["layout"]
            out.append({"id": c["id"], "ini_q": qs[k], "fim_q": qs[k + 1], "layout": lay, "video": f"tela/{c['id']}.mp4" if "tela" in c else None,
                        "janela": j, "zoom": c["zoom"], "origem": c["origem"]})
        # sobreposições (Diego, 15/12/2026): título ou logo só sobre o véu do DS, na área do produto; fora delas, o app limpo
        tits, veus, logo, mascote = [], [], None, None
        pos = {c["id"]: k for k, c in enumerate(cenas)}
        for o in cn["sobreposicoes"]:
            if "mascote" in o:
                m = o["mascote"]; k = pos[m["cena"]]
                mascote = {"ini": ancora(m["de"], pal) - 0.05, "fim": qs[k + 1] / FPS, "x": m["x"], "y": m["y"], "d": m["d"]}
                continue
            if "logo" in o:
                logo = {"ini": ancora(o["logo"]["de"], pal) - 0.05, "fim": ancora(o["logo"]["ate"], pal) - 0.3, "x": 540, "y": 806}
                veus.append({"ini": logo["ini"] - 0.1, "fim": logo["fim"] + 0.24})
                continue
            k = pos[o["cena"]]
            if cenas[k]["layout"] == "diego":
                sys.exit(f"sobreposição sobre o Diego em tela cheia: {o}")
            ini = qs[k] / FPS
            fim_t = qs[k + 1] / FPS if "dur" not in o else min(qs[k + 1] / FPS, ini + o["dur"])
            d = cn["titulos"][o["titulo"]]
            if d["tipo"] == "gancho":
                ls = [{"texto": l["texto"], "tam": l["tam"], "em": max(0.0, ancora(l["ancora"], pal) - 0.04), "cor": l.get("cor")} for l in d["linhas"]]
            else:
                tam = cn["titulos"]["_tam"][d["tipo"]]
                ls = [{"texto": l["texto"], "tam": tam, "em": ini + 0.06 * i, "cor": None} for i, l in enumerate(d["linhas"])]
            # o título sai junto com o corte; se termina antes do fim da cena, some em 160 ms e o véu abre
            tits.append({"tipo": d["tipo"], "ini": ini, "fim": fim_t, "numero": d.get("numero"), "linhas": ls,
                         "sai": fim_t < qs[k + 1] / FPS - 1e-6})
            veus.append({"ini": ini, "fim": fim_t})
        cta_c = next(c for c in out if c["layout"] == "cta")
        p = {"fps": FPS, "largura": 1080, "altura": 1920, "quadros": qs[-1], "seamY": cn["seam_y"], "diegoY": cn["diego_y"],
             "telaAltura": 2348, "legendaY": cn["legenda_y"], "tituloY": cn["titulo_y"], "cenas": out,
             "titulos": tits, "veus": veus, "legendas": legendas, "logo": logo, "mascote": mascote,
             "cta": {"ini": cta_c["ini_q"] / FPS, "rotulo": cn["cta"]["rotulo"], "destino": cn["cta"]["destino"], "entrada": cn["cta"]["entrada_ms"]}}
        json.dump(p, open(f"_tmp/props_{v}.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(cenas)} cenas · {len(legendas)} grupos de legenda · {qs[-1]} quadros ({qs[-1] / FPS:.2f} s)")
    for k, c in enumerate(cenas):
        tl = f"tela {c['tela']:.2f}–{c['tela'] + (qs[k + 1] - qs[k]) / FPS:.2f}" if "tela" in c else "Diego em tela cheia"
        print(f"  {c['id']:>4} {c['layout']:>8} {qs[k] / FPS:6.2f}–{qs[k + 1] / FPS:6.2f} ({(qs[k + 1] - qs[k]) / FPS:4.2f} s) {tl}")
    for g in legendas:
        print("   |", " ".join(w["t"] for w in g["p"]), f"[{g['ini']:.2f}–{g['fim']:.2f}]")


def telas():
    os.makedirs("public/tela", exist_ok=True)
    p = json.load(open("_tmp/props_exata.json"))
    fonte = {c["id"]: c["tela"] for c in cn["cenas"] if "tela" in c}
    for f in os.listdir("public/tela"):  # tira trechos de cenas que não existem mais
        if f[:-4] not in fonte:
            os.remove(f"public/tela/{f}")
    for c in p["cenas"]:
        if c["id"] not in fonte:
            continue
        dur = (c["fim_q"] - c["ini_q"]) / FPS + 0.2
        # gravação de tela do iPhone: BT.709 em faixa cheia → faixa de vídeo (conversão técnica, sem ajuste de cor)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{fonte[c['id']]:.3f}", "-i", "fonte/tela.mp4", "-t", f"{dur:.3f}",
                        "-vf", f"fps={FPS},scale=1080:2348:in_range=full:out_range=tv:flags=lanczos,format=yuv420p", "-an",
                        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", "15", "-color_primaries", "bt709",
                        "-color_trc", "bt709", "-colorspace", "bt709", f"public/tela/{c['id']}.mp4"], check=True)
        print("tela", c["id"], f"{fonte[c['id']]:.2f} s +{dur:.2f} s")


def _ler(caminho, sr=48000):
    import soundfile as sf
    from scipy.signal import resample_poly
    x, r = sf.read(caminho, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    if r != sr:
        g = math.gcd(r, sr); x = resample_poly(x, sr // g, r // g)
    return x


def _lufs_evento(x, sr):
    """Loudness do evento: o maior valor em janelas de 400 ms (momentânea), como em design-system/sons/README.md."""
    import pyloudnorm as pyln
    m = pyln.Meter(sr, block_size=0.4)
    best = -120.0
    h = int(0.1 * sr); w = int(0.4 * sr)
    if len(x) < w + h:  # som curto (clique, chicote): mede a janela de 400 ms que o contém
        x = np.pad(x, (0, w + h - len(x)))
    for i in range(0, max(1, len(x) - w), h):
        seg = x[i:i + w]
        if len(seg) < w: break
        try:
            v = m.integrated_loudness(seg)
        except Exception:
            continue
        if np.isfinite(v): best = max(best, v)
    return best


def sons():
    import soundfile as sf, pyloudnorm as pyln
    sr = 48000
    a = ed["audio"]
    # voz: passa-alta 70 Hz + redução leve de ruído (FORMATOS_REELS.md, 10.1); ganho linear até −14 LUFS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_tmp/voz_bruta.wav", "-af", f"highpass=f={a['passa_alta_hz']},{a['afftdn']}",
                    "-ar", str(sr), "-c:a", "pcm_f32le", "_tmp/voz_tratada.wav"], check=True)
    voz = _ler("_tmp/voz_tratada.wav")
    meter = pyln.Meter(sr)
    lv = meter.integrated_loudness(voz)
    voz *= 10 ** ((a["lufs_master"] - lv) / 20)
    ref = a["lufs_master"]
    p = json.load(open("_tmp/props_exata.json"))
    dur = p["quadros"] / FPS
    mix = np.zeros(int(dur * sr) + sr)
    mix[:len(voz)] += voz
    s = cn["sons"]
    eventos = []
    corte = next(c for c in p["cenas"] if c["id"] == s["keen"]["no_corte"])["ini_q"] / FPS
    eventos.append(("keen", s["keen"], corte - s["keen"]["pico_s"]))
    if p.get("mascote"):
        eventos.append(("mascote", s["mascote"], p["mascote"]["ini"]))
    if p["logo"]:
        eventos.append(("logo", s["logo"], p["logo"]["ini"]))
    eventos.append(("clack", s["clack"], p["cta"]["ini"] + (p["cta"]["entrada"] + s["clack"]["depois_da_entrada_ms"]) / 1000))
    rel = []
    for nome, e, t0 in eventos:
        x = _ler(e["arquivo"])
        le = _lufs_evento(x, sr)
        g = 10 ** (((ref + e["rel_db"]) - le) / 20)
        i0 = int(round(t0 * sr))
        if i0 < 0:
            x = x[-i0:]; i0 = 0
        mix[i0:i0 + len(x)] += x[: len(mix) - i0] * g
        rel.append({"som": nome, "em_s": round(t0, 3), "rel_db": e["rel_db"], "ganho_db": round(20 * math.log10(g), 1)})
    mix = mix[: int(round(dur * sr))]
    sf.write("_tmp/mix_pre.wav", mix, sr, subtype="FLOAT")
    # master: ganho linear até −14 LUFS e limitador com sobreamostragem 4× (pico verdadeiro ≤ −1 dBTP)
    lm = meter.integrated_loudness(mix)
    ganho = a["lufs_master"] - lm
    for _ in range(4):  # o limitador come um pouco do loudness: compensa o ganho até ficar em −14,0 ± 0,1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_tmp/mix_pre.wav", "-af",
                        f"volume={ganho:.3f}dB,aresample=192000,alimiter=limit={10 ** (-1.3 / 20):.5f}:attack=1:release=60:level=false,aresample=48000",
                        "-c:a", "pcm_s24le", "_tmp/mix.wav"], check=True)
        lf = meter.integrated_loudness(_ler("_tmp/mix.wav"))
        if abs(lf - a["lufs_master"]) <= 0.1:
            break
        ganho += a["lufs_master"] - lf
    json.dump(rel, open("_tmp/sons.json", "w"), indent=1)
    print("efeitos:", rel)
    print(subprocess.run(["ffmpeg", "-hide_banner", "-i", "_tmp/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr.split("Summary:")[-1])


def render(somente=None):
    os.makedirs(REV, exist_ok=True)
    for v in VERSOES:
        if somente and v != somente:
            continue
        mudo = os.path.abspath(f"_tmp/video_{v}.mp4")
        subprocess.run(["npx", "remotion", "render", "src/index.ts", "ReelMuse", mudo, f"--props={os.path.abspath(f'_tmp/props_{v}.json')}",
                        f"--public-dir={os.path.abspath('public')}", "--codec=h264", "--crf=16", "--muted", "--concurrency=3",
                        "--log=error"], cwd=REMOTION, check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mudo, "-i", "_tmp/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{REV}/{NOMES[v]}.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{REV}/{NOMES[v]}.mp4", "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "26",
                        "-c:a", "aac", "-b:a", "128k", f"{REV}/{NOMES[v]}_previa.mp4"], check=True)
        print("ok", f"{REV}/{NOMES[v]}.mp4")


def quadros():
    os.makedirs(f"{REV}/qa_frames", exist_ok=True)
    for v in VERSOES:
        p = json.load(open(f"_tmp/props_{v}.json"))
        arq = f"{REV}/{NOMES[v]}.mp4"
        ts = [((c["ini_q"] + c["fim_q"]) / 2) / FPS for c in p["cenas"]]
        sel = "+".join(f"eq(n,{round(t * FPS)})" for t in ts)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", arq, "-vf", f"select='{sel}',scale=270:480,tile=10x2", "-frames:v", "1",
                        f"{REV}/qa_frames/cenas_{v}.jpg"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", arq, "-vf", "fps=1,scale=216:384,tile=13x4", "-frames:v", "1",
                        f"{REV}/qa_frames/um_por_segundo_{v}.jpg"], check=True)
    print("ok quadros")


if __name__ == "__main__":
    passo = sys.argv[1]
    {"props": props, "telas": telas, "sons": sons, "quadros": quadros}.get(passo, lambda: render(sys.argv[2] if len(sys.argv) > 2 else None))()
