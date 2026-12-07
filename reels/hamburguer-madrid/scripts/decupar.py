"""Decupagem da voz (pedido do Diego, 06/12/2026: "o mínimo de espaço possível entre um take e outro... acabou uma
palavra minha, já começa a outra. Isso entra em cada take").

Entrada: os takes limpos (_tmp/voz/vozNN_limpo.wav, scripts/limpar_voz.py) e o tempo de cada palavra no take
(_tmp/palavras_take.json, scripts/alinhar.py).
- Começo e fim de cada take: 35 ms antes da 1ª palavra; depois da última, a voz vai até a energia cair 30 dB abaixo do
  nível da fala (máximo 150 ms), para não comer o "s" final.
- Dentro do take: nada é cortado; a frase fica inteira, com as pausas e os respiros como foram gravados (Diego,
  07/12/2026: "cada gravação não precisa ser decupada dentro da gravação, só o começo e final da frase... o que precisa
  ser decupado é entre as gravações"). A REV1 e a primeira REV2 cortavam pausas e respiros dentro do take.
- Entre takes: nenhum silêncio além dessas folgas. Junções com cruzamento de 8 ms. Takes com o mesmo nível (RMS da fala).
  A voz nunca é acelerada.
Uso (de dentro de reels/hamburguer-madrid/): python3 scripts/decupar.py
Saída: public/voz.wav, _tmp/trechos.json e _tmp/palavras.json (cada palavra no tempo do Reel)
"""
import json, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

SR = 48000
PRE, POS_MIN, POS_MAX = 0.035, 0.045, 0.150
XF = int(0.008 * SR)
CAUDA = 1.6
os.makedirs("public", exist_ok=True)
sos_banda = butter(4, [100, 8000], btype="band", fs=SR, output="sos")
sos_hp = butter(2, 70, btype="high", fs=SR, output="sos")
d = json.load(open("edicao.json", encoding="utf-8"))
pal = json.load(open("_tmp/palavras_take.json", encoding="utf-8"))


def energia(x):
    b = sosfiltfilt(sos_banda, x)
    fl = int(0.005 * SR)
    n = len(b) // fl
    return 20 * np.log10(np.sqrt((b[: n * fl].reshape(n, fl) ** 2).mean(1)) + 1e-12), 0.005


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


takes = []
for fa in d["falas"]:
    x, sr = sf.read(f"_tmp/voz/{fa['take']}_limpo.wav", dtype="float64")
    x = sosfiltfilt(sos_hp, x)
    ws = [w for w in pal if w["fala"] == fa["id"]]
    db, h = energia(x)
    nivel = np.percentile(db, 95)
    e = lambda a, b: db[int(a / h):max(int(a / h) + 1, int(b / h))].max()
    # fim do take: segue a energia
    fim = ws[-1]["fim"] + POS_MIN
    while fim < ws[-1]["fim"] + POS_MAX and fim < len(x) / SR - h and db[int(fim / h)] > nivel - 30:
        fim += h
    segs = [[max(0.0, ws[0]["ini"] - PRE), min(fim, len(x) / SR)]]  # o take inteiro, só sem o silêncio do começo e do fim
    cortes = []
    fala = np.concatenate([x[int(a * SR):int(b * SR)] for a, b in segs])
    takes.append({"fa": fa, "x": x, "segs": segs, "nivel": rms_db(fala), "ws": ws, "cortes": cortes})

alvo = float(np.mean([t["nivel"] for t in takes]))
voz = np.zeros(0)
trechos, palavras = [], []
for t in takes:
    g = 10 ** ((alvo - t["nivel"]) / 20)
    for k, (a, b) in enumerate(t["segs"]):
        seg = t["x"][int(round(a * SR)):int(round(b * SR))].copy() * g
        seg[:XF] *= np.linspace(0, 1, XF); seg[-XF:] *= np.linspace(1, 0, XF)
        ini = max(0, len(voz) - XF)
        novo = np.zeros(ini + len(seg)); novo[:len(voz)] = voz; novo[ini:] += seg; voz = novo
        trechos.append({"fala": t["fa"]["id"], "take": t["fa"]["take"], "trecho": k, "in": round(a, 4), "out": round(b, 4), "inicio": round(ini / SR, 4)})
    # palavras no tempo do Reel
    for w in t["ws"]:
        for tr in trechos:
            if tr["fala"] == t["fa"]["id"] and tr["in"] - 0.05 <= w["ini"] < tr["out"]:
                desl = tr["inicio"] - tr["in"]
                palavras.append({"fala": w["fala"], "texto": w["texto"], "ini": round(max(w["ini"], tr["in"]) + desl, 3),
                                 "fim": round(min(w["fim"], tr["out"]) + desl, 3), "prob": w["prob"]})
                break
        else:
            raise SystemExit(f"palavra fora dos trechos: {w}")
voz = np.concatenate([voz, np.zeros(int(CAUDA * SR))])
sf.write("public/voz.wav", voz.astype(np.float32), SR, subtype="FLOAT")
json.dump(trechos, open("_tmp/trechos.json", "w"), indent=1)
json.dump(palavras, open("_tmp/palavras.json", "w"), ensure_ascii=False, indent=0)
bruto = sum(len(t["x"]) for t in takes) / SR
print(f"{len(takes)} takes, {bruto:.2f} s brutos → {len(voz) / SR - CAUDA:.2f} s de voz decupada ({len(trechos)} trechos) + {CAUDA} s de cauda")
for t in takes:
    ws = t["ws"]
    print(f"  {t['fa']['id']}: {sum(b - a for a, b in t['segs']):.2f} s · ajuste {alvo - t['nivel']:+.1f} dB")
