#!/usr/bin/env python3
"""Alinhamento forçado palavra a palavra (wav2vec2 PT, CTC; torchaudio.functional.forced_align) do texto de cada bloco
(a fala gravada, transcrição large-v3 com as correções do rev1.json) sobre a voz já decupada (_tmp/public/voz.wav).
É o tempo da legenda que acende palavra a palavra (padrão de edição, CLAUDE.md 12; mesmo método dos Reels da Disney e de Roma).
Números e nomes estrangeiros são alinhados por uma grafia de pronúncia (só para o alinhamento; a legenda mostra a grafia certa).
Uso (de dentro de rev1/): python3 alinhar.py   →   _tmp/palavras.json  [{bloco, texto, ini, fim, prob}] no tempo do Reel
"""
import importlib.util
import json
import os
import re
import unicodedata

import numpy as np
import soundfile as sf
import torch
import torchaudio
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"
PRONUNCIA = {
    "28": "vinteeoito", "30": "trinta", "7": "sete", "60": "sessenta",
    "piazza": "piatsa", "popolo": "pópolo", "pincio": "pintchio", "navona": "navona",
    "trastevere": "trastévere", "garibaldi": "garibaldi", "sistina": "sistina",
}

spec = importlib.util.spec_from_file_location("rev1", os.path.join(AQUI, "rev1.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
d = r.carregar()
blocos, _, _ = r.linha_do_tempo(d, usar_alinhamento=False)

proc = Wav2Vec2Processor.from_pretrained(MODELO)
mod = Wav2Vec2ForCTC.from_pretrained(MODELO).eval()
voc = proc.tokenizer.get_vocab()
blank = voc[proc.tokenizer.pad_token]
sep = voc.get("|")


def tokens(w):
    w = PRONUNCIA.get(re.sub(r"[.,:;!?]", "", w.lower()), w.lower())
    w = re.sub(r"[^a-záàâãéêíóôõúüç]", "", w)
    out = []
    for ch in w:
        if ch in voc:
            out.append(voc[ch])
        else:
            base = unicodedata.normalize("NFD", ch)[0]
            if base in voc:
                out.append(voc[base])
    return out


a, sr = sf.read(os.path.join(r.PUBLIC, "voz.wav"))
x = resample_poly(a, 1, 3).astype(np.float32)  # 48 kHz → 16 kHz
saida = []
for b in d["voz"]["ordem"]:
    j0, j1, lst = blocos[b]
    s0, s1 = int(max(0, j0) * 16000), int(j1 * 16000)
    with torch.inference_mode():
        em = torch.log_softmax(mod(proc(x[s0:s1], sampling_rate=16000, return_tensors="pt").input_values).logits, dim=-1)
    alvo, dono = [], []
    for i, w in enumerate(lst):
        tk = tokens(w["t"])
        if alvo and sep is not None:
            alvo.append(sep)
            dono.append(None)
        for t in tk:
            alvo.append(t)
            dono.append(i)
    rot, sc = torchaudio.functional.forced_align(em, torch.tensor([alvo], dtype=torch.int32), blank=blank)
    rot, sc = rot[0].tolist(), sc[0].exp().tolist()
    passo = (s1 - s0) / 16000 / em.shape[1]
    k, prev = -1, blank
    ini, fim, prob = {}, {}, {}
    for q, (rr, p) in enumerate(zip(rot, sc)):
        if rr != blank and (rr != prev or q == 0):
            k += 1
        if rr != blank and 0 <= k < len(dono) and dono[k] is not None:
            i = dono[k]
            ini.setdefault(i, q)
            fim[i] = q + 1
            prob.setdefault(i, []).append(p)
        prev = rr
    for i, w in enumerate(lst):
        t0 = s0 / 16000 + ini.get(i, 0) * passo
        t1 = s0 / 16000 + fim.get(i, 0) * passo
        saida.append({"bloco": b, "texto": w["t"], "ini": round(t0, 3), "fim": round(t1, 3), "prob": round(float(np.mean(prob.get(i, [0]))), 3)})
os.makedirs(r.TMP, exist_ok=True)
json.dump(saida, open(os.path.join(r.TMP, "palavras.json"), "w"), ensure_ascii=False, indent=0)
fracas = [p for p in saida if p["prob"] < 0.5]
print(f"{len(saida)} palavras alinhadas; {len(fracas)} com probabilidade < 0,5: " + ", ".join(f"{p['texto']}({p['prob']})" for p in fracas))
for b in d["voz"]["ordem"]:
    print(f"  {b}: " + " ".join(f"{p['texto']}[{p['ini']:.2f}]" for p in saida if p["bloco"] == b))
