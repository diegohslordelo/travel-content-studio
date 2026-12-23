"""Acha os trechos com voz na gravação do quarto (energia na faixa 120–4.000 Hz, janelas de 10 ms) e as pausas.
Serve para escrever edicao.json (entrada e saída de cada trecho cortadas no silêncio).
Uso (de dentro de reels/amsterdam-nao-te-quer/): python3 scripts/segmentar.py
Saída: _tmp/segmentos.json [[ini, fim], ...] e um resumo"""
import json, subprocess
import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 48000
H = int(0.01 * SR)
F = "fonte/quarto/ams_quarto.mp4"
p = subprocess.run(["ffmpeg", "-v", "error", "-i", F, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(p, dtype=np.float32).astype(np.float64)
y = sosfiltfilt(butter(4, [120, 4000], "bandpass", fs=SR, output="sos"), x)
n = len(y) // H
e = 10 * np.log10(np.mean(y[:n * H].reshape(n, H) ** 2, axis=1) + 1e-12)
pico, piso = np.percentile(e, 98), np.percentile(e, 10)
lim = max(piso + 10, pico - 38)
voz = e > lim


def fecha(v, k, val):
    v = v.copy(); i = 0
    while i < len(v):
        if v[i] == (not val):
            j = i
            while j < len(v) and v[j] == (not val): j += 1
            if j - i < k and i > 0 and j < len(v): v[i:j] = val
            i = j
        else:
            i += 1
    return v


voz = fecha(voz, 8, True)   # buracos < 80 ms
voz = fecha(voz, 6, False)  # ilhas < 60 ms
seg, i = [], 0
while i < n:
    if voz[i]:
        j = i
        while j < n and voz[j]: j += 1
        seg.append([round(i * 0.01, 2), round(j * 0.01, 2)]); i = j
    else:
        i += 1
print(f"piso {piso:.1f} dB, pico {pico:.1f} dB, limiar {lim:.1f} dB")
for k, (a, b) in enumerate(seg):
    gap = a - seg[k - 1][1] if k else a
    print(f"{a:7.2f}–{b:7.2f}  ({b - a:5.2f} s)  pausa antes {gap:5.2f}")
json.dump(seg, open("_tmp/segmentos.json", "w"))
