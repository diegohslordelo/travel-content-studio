"""Alinhamento forçado palavra a palavra (wav2vec2 PT, CTC; torchaudio forced_align) do texto de cada tomada (edicao.json,
a fala gravada) sobre a voz decupada (_tmp/voz_bruta.wav). É o tempo em que cada palavra da legenda acende.
Adaptado de reels/disney-atracoes/scripts/alinhar.py. Uso (de dentro de reels/muse-gestor/): python3 scripts/alinhar.py
Saída: _tmp/palavras.json  [{fala, texto, ini, fim, prob}] no tempo do Reel"""
import json, re, unicodedata
import numpy as np, soundfile as sf, torch, torchaudio
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

MODELO = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"
PRONUNCIA = {"muse": "miuse", "e-mail": "imeil", "ia": "ia", "prompt": "prompti"}
proc = Wav2Vec2Processor.from_pretrained(MODELO)
mod = Wav2Vec2ForCTC.from_pretrained(MODELO).eval()
voc = proc.tokenizer.get_vocab(); blank = voc[proc.tokenizer.pad_token]; sep = voc.get("|")

def tokens(w):
    w = PRONUNCIA.get(w.lower().strip(".,:;!?"), w.lower())
    w = re.sub(r"[^a-záàâãéêíóôõúüç]", "", w)
    out = []
    for ch in w:
        if ch in voc: out.append(voc[ch])
        else:
            b = unicodedata.normalize("NFD", ch)[0]
            if b in voc: out.append(voc[b])
    return out

d = json.load(open("edicao.json")); tre = json.load(open("_tmp/trechos.json"))
a, sr = sf.read("_tmp/voz_bruta.wav"); x = resample_poly(a, 1, 3).astype(np.float32)
saida = []
for tk, t in zip(d["tomadas"], tre):
    s0, s1 = int(t["reel0"] * 16000), int((t["reel0"] + t["dur"]) * 16000)
    with torch.inference_mode():
        em = torch.log_softmax(mod(proc(x[s0:s1], sampling_rate=16000, return_tensors="pt").input_values).logits, dim=-1)
    pal = tk["texto"].split(); alvo, dono = [], []
    for i, w in enumerate(pal):
        if alvo and sep is not None: alvo.append(sep); dono.append(None)
        for k in tokens(w): alvo.append(k); dono.append(i)
    rot, sc = torchaudio.functional.forced_align(em, torch.tensor([alvo], dtype=torch.int32), blank=blank)
    rot, sc = rot[0].tolist(), sc[0].exp().tolist()
    passo = (s1 - s0) / 16000 / em.shape[1]
    k, prev = -1, blank; ini, fim, prob = {}, {}, {}
    for q, (r, p) in enumerate(zip(rot, sc)):
        if r != blank and (r != prev or q == 0): k += 1
        if r != blank and 0 <= k < len(dono) and dono[k] is not None:
            i = dono[k]; ini.setdefault(i, q); fim[i] = q + 1; prob.setdefault(i, []).append(p)
        prev = r
    for i, w in enumerate(pal):
        saida.append({"fala": tk["id"], "texto": w, "ini": round(s0 / 16000 + ini.get(i, 0) * passo, 3),
                      "fim": round(s0 / 16000 + fim.get(i, 0) * passo, 3), "prob": round(float(np.mean(prob.get(i, [0]))), 3)})
json.dump(saida, open("_tmp/palavras.json", "w"), ensure_ascii=False, indent=0)
fr = [p for p in saida if p["prob"] < 0.5]
print(f"{len(saida)} palavras; {len(fr)} com prob < 0,5: " + ", ".join(f"{p['texto']}({p['prob']})" for p in fr))
for tk in d["tomadas"]:
    print(f"  {tk['id']}: " + " ".join(f"{w['texto']}[{w['ini']:.2f}]" for w in saida if w["fala"] == tk["id"]))
