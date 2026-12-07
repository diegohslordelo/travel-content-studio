"""Desreverberação leve das narrações (WPE) + redução de ruído suave.
Roda de dentro de reels/hamburguer-madrid/. Entrada: fonte/voz/vozNN.wav. Saída: _tmp/voz/vozNN_limpo.wav
Uso: python3 scripts/limpar_voz.py [taps] [delay] [prop_ruido]
"""
import glob, os, sys, numpy as np, soundfile as sf
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft
import noisereduce as nr

TAPS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
DELAY = int(sys.argv[2]) if len(sys.argv) > 2 else 3
PROP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5   # redução parcial: evita som robotizado
SIZE, SHIFT = 1024, 256
os.makedirs("_tmp/voz", exist_ok=True)
for f in sorted(glob.glob("fonte/voz/voz??.wav")):
    a, sr = sf.read(f, dtype="float64")
    Y = stft(a[None, :], size=SIZE, shift=SHIFT).transpose(2, 0, 1)   # F x D x T
    Z = wpe(Y, taps=TAPS, delay=DELAY, iterations=3, statistics_mode="full").transpose(1, 2, 0)
    z = istft(Z, size=SIZE, shift=SHIFT)[0][: len(a)]
    if PROP > 0:
        z = nr.reduce_noise(y=z, sr=sr, stationary=True, prop_decrease=PROP, n_fft=2048)
    z = z * (np.abs(a).max() / (np.abs(z).max() + 1e-9))   # mesmo pico do original
    out = "_tmp/voz/" + os.path.basename(f).replace(".wav", "_limpo.wav")
    sf.write(out, z.astype("float32"), sr)
    print(out)
