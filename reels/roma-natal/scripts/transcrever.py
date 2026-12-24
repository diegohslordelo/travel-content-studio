"""Transcreve as 6 narrações (fonte/voz/1..6.m4a) com Whisper large-v3. Saída: _tmp/words.json"""
import json, glob, os, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
W = {}
for f in sorted(glob.glob("fonte/voz/*.m4a")):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    s, _ = m.transcribe(np.frombuffer(pcm, np.float32), language="pt", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    ws = [[round(w.start, 2), round(w.end, 2), w.word, round(w.probability, 2)] for x in s for w in x.words]
    W[os.path.basename(f)[0]] = ws
    print(f, " ".join(f"{w[2].strip()}[{w[0]}-{w[1]}|{w[3]}]" for w in ws), flush=True)
json.dump(W, open("_tmp/words.json", "w"), ensure_ascii=False)
