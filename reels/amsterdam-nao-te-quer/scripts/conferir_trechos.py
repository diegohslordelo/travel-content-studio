"""2ª leitura, isolada, dos trechos duvidosos (começos falsos). Uso: python3 scripts/conferir_trechos.py ini-fim [...]"""
import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
for a in sys.argv[1:]:
    i, f = map(float, a.split("-"))
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(i), "-t", str(f - i), "-i", "fonte/quarto/ams_quarto.mp4", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    s, _ = m.transcribe(np.frombuffer(p, np.float32), language="pt", word_timestamps=True, beam_size=3, condition_on_previous_text=False)
    print(a, " ".join(f"{w.word.strip()}[{i + w.start:.2f}-{i + w.end:.2f}|{w.probability:.2f}]" for x in s for w in x.words), flush=True)
