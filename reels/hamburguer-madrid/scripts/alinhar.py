"""Alinhamento forçado palavra a palavra (wav2vec2 PT, CTC; torchaudio.functional.forced_align) do texto de cada fala
(edicao.json) sobre o take já limpo (_tmp/voz/vozNN_limpo.wav). É a base da decupagem (pausas entre palavras) e do
tempo da legenda que acende palavra a palavra. Palavras com grafia diferente da fala (números, nomes em inglês) usam a
pronúncia de "pron" só no alinhamento; a legenda mostra o texto.
Uso (de dentro de reels/hamburguer-madrid/): python3 scripts/alinhar.py
Saída: _tmp/palavras_take.json  [{fala, take, texto, ini, fim, prob}] no tempo do take"""
import json, re, unicodedata
import numpy as np
import soundfile as sf
import torch, torchaudio
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

MODELO = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"
proc = Wav2Vec2Processor.from_pretrained(MODELO)
mod = Wav2Vec2ForCTC.from_pretrained(MODELO).eval()
voc = proc.tokenizer.get_vocab()
blank = voc[proc.tokenizer.pad_token]
sep = voc.get("|")


def tokens(txt):
    out = []
    for ch in re.sub(r"[^a-záàâãéêíóôõúüç ]", "", txt.lower()):
        if ch == " ":
            continue
        if ch in voc:
            out.append(voc[ch])
        else:
            base = unicodedata.normalize("NFD", ch)[0]
            if base in voc:
                out.append(voc[base])
    return out


d = json.load(open("edicao.json", encoding="utf-8"))
saida = []
for fa in d["falas"]:
    a, sr = sf.read(f"_tmp/voz/{fa['take']}_limpo.wav")
    x = resample_poly(a, 1, 3).astype(np.float32)
    with torch.inference_mode():
        em = torch.log_softmax(mod(proc(x, sampling_rate=16000, return_tensors="pt").input_values).logits, dim=-1)
    palavras = fa["texto"].split()
    pron = fa.get("pron", {})
    alvo, dono = [], []
    for i, w in enumerate(palavras):
        falado = pron.get(w, w.replace("-", ""))
        tk = tokens(falado)
        if alvo and sep is not None:
            alvo.append(sep); dono.append(None)
        for t in tk:
            alvo.append(t); dono.append(i)
    rot, sc = torchaudio.functional.forced_align(em, torch.tensor([alvo], dtype=torch.int32), blank=blank)
    rot, sc = rot[0].tolist(), sc[0].exp().tolist()
    passo = len(x) / 16000 / em.shape[1]
    k, prev = -1, blank
    ini, fim, prob = {}, {}, {}
    for q, (r, p) in enumerate(zip(rot, sc)):
        if r != blank and (r != prev or q == 0):
            k += 1
        if r != blank and 0 <= k < len(dono) and dono[k] is not None:
            i = dono[k]
            ini.setdefault(i, q); fim[i] = q + 1; prob.setdefault(i, []).append(p)
        prev = r
    for i, w in enumerate(palavras):
        saida.append({"fala": fa["id"], "take": fa["take"], "texto": w, "ini": round(ini.get(i, 0) * passo, 3),
                      "fim": round(fim.get(i, 0) * passo, 3), "prob": round(float(np.mean(prob.get(i, [0]))), 3)})
json.dump(saida, open("_tmp/palavras_take.json", "w"), ensure_ascii=False, indent=0)
fracas = [p for p in saida if p["prob"] < 0.5]
print(f"{len(saida)} palavras alinhadas; {len(fracas)} com probabilidade < 0,5: " + ", ".join(f"{p['texto']}({p['prob']})" for p in fracas))
