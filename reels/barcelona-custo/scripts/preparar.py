"""Decupagem da voz: corta cada bloco nos trechos de edicao.json, aplica passa-alta e redução leve de ruído, iguala o nível
entre blocos pelo RMS da fala e junta tudo, sem silêncio digital (o espaço entre blocos é o tom do quarto que sobra nas
pontas de cada trecho).
Desde a REV4 (edicao.json → audio.aperto.ativo), cada trecho é aparado na energia da voz antes de entrar, e as respirações
entre palavras saem (scripts/aperto.py): sobra só o necessário para não cortar palavra. Sem o aperto, como até a REV3, o
trecho entra inteiro, num número inteiro de quadros a 30 qps.
A voz só é acelerada na variante que pede (edicao.json, variantes.<v>.alvo_s; pedido do Diego, 04/12/2026): a voz inteira,
por igual, sem mudar o tom (rubberband), até a duração total pedida; a cauda do CTA não muda.
Uso (de dentro de reels/barcelona-custo/): VARIANTE=original python3 scripts/preparar.py
Saída: public/<variante>/voz.wav (48 kHz mono, sem loudness final) e _tmp/<variante>/trechos.json (onde cada trecho cai
no Reel); na variante acelerada, também _tmp/<variante>/velocidade.json"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variante as V

SR = 48000
d = V.edicao()
FPS = d["fps"]
A = d["audio"]
V.pastas()


def le(fonte):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"fonte/voz/{fonte}.m4a", "-ac", "1", "-ar", str(SR), "-af",
                        f"highpass=f={A['passa_alta_hz']},{A['afftdn']}", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


fi, fo = int(A["fade_in_ms"] / 1000 * SR), int(A["fade_out_ms"] / 1000 * SR)
AP = A.get("aperto") if A.get("aperto", {}).get("ativo") else None
if AP:
    from aperto import apertar
    arq = os.path.join("_tmp", "cortes.json")
    if not os.path.exists(arq):
        sys.exit("falta _tmp/cortes.json (palavras no tempo da gravação): rode scripts/cortes.py antes")
    PAL = json.load(open(arq))
pedacos, trechos, t, antes = [], [], 0.0, 0.0
for fa in d["falas"]:
    x = le(fa["fonte"])
    nivel = rms_db(np.concatenate([x[int(a * SR):int(b * SR)] for a, b in fa["trechos"]]))
    for k, (a, b) in enumerate(fa["trechos"]):
        antes += b - a
        if not AP:  # até a REV3: o trecho inteiro, num número inteiro de quadros
            nq = round((b - a) * FPS)
            partes = [(a, a + nq / FPS)]
        else:  # REV4: aparado na energia da voz (scripts/aperto.py), no ponto exato, sem arredondar para o quadro
            partes, info = apertar(x, (a, b), PAL[fa["id"]]["palavras"], AP)
        for j, (p, q) in enumerate(partes):
            n = int(round((q - p) * SR))
            seg = x[int(round(p * SR)):int(round(p * SR)) + n].copy()
            seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
            pedacos.append((seg, nivel))
            nome = f"{fa['id']}.{k}" + (f".{j}" if len(partes) > 1 else "")
            trechos.append({"fala": fa["id"], "trecho": nome, "fonte": fa["fonte"], "in": round(p, 4), "out": round(q, 4),
                            "inicio": round(t, 4), "dur_s": round(n / SR, 4),
                            **({"trecho_edicao": [a, b]} if AP else {})})
            t += n / SR
alvo = float(np.mean([nv for _, nv in pedacos]))
voz = np.concatenate([s * 10 ** ((alvo - nv) / 20) for s, nv in pedacos])
vel = 1.0
if d["alvo_s"]:
    vel = t / (d["alvo_s"] - d["cauda_s"])
    tmp_in, tmp_out = os.path.join(V.TMP, "voz_1x.wav"), os.path.join(V.TMP, "voz_rb.wav")
    sf.write(tmp_in, voz.astype(np.float32), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_in, "-af", f"rubberband=tempo={vel:.6f}:pitchq=quality:formant=preserved",
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le", tmp_out], check=True)
    voz, _ = sf.read(tmp_out)
    n_alvo = int(round(t / vel * SR))
    voz = np.concatenate([voz, np.zeros(max(0, n_alvo - len(voz)))])[:n_alvo]
    for tr in trechos:
        tr["inicio"] = round(tr["inicio"] / vel, 4)
        tr["dur_s"] = round(tr["dur_s"] / vel, 4)
    json.dump({"velocidade": vel, "voz_1x_s": t, "voz_s": t / vel, "base": d["base"]}, open(os.path.join(V.TMP, "velocidade.json"), "w"), indent=1)
    t = t / vel
voz = np.concatenate([voz, np.zeros(int(d["cauda_s"] * SR))])
sf.write(os.path.join(V.PUB, "voz.wav"), voz.astype(np.float32), SR, subtype="FLOAT")
json.dump(trechos, open(os.path.join(V.TMP, "trechos.json"), "w"), indent=1)
if AP:
    print(f"[{V.VAR}] aperto: voz {antes:.3f} s → {t:.3f} s ({t - antes:+.3f} s)")
print(f"[{V.VAR}] voz {t:.3f} s + cauda {d['cauda_s']} s = {len(voz) / SR:.3f} s em {len(trechos)} trechos (nível alvo {alvo:.1f} dB RMS)"
      + (f" · velocidade {vel:.4f}×" if vel != 1 else ""))
for fa in d["falas"]:
    ts = [x for x in trechos if x["fala"] == fa["id"]]
    print(f"  {fa['id']} {ts[0]['inicio']:6.2f}–{ts[-1]['inicio'] + ts[-1]['dur_s']:6.2f}  {fa['texto'][:70]}")
