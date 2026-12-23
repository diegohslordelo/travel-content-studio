"""Transcreve a gravação do quarto (fonte/quarto/ams_quarto.mp4, Drive: Amsterdam/Amsterdam n quer você la) com Whisper large-v3
(faster-whisper, CPU, int8), com o tempo de cada palavra. É a 1ª leitura; o texto de edicao.json segue a fala gravada.
Uso (de dentro de reels/amsterdam-nao-te-quer/): python3 scripts/transcrever.py
Saída: _tmp/words_large-v3.json  [[ini, fim, palavra, prob], ...] e _tmp/texto_large-v3.txt (um segmento por linha)"""
import json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

os.makedirs("_tmp", exist_ok=True)
FONTE = "fonte/quarto/ams_quarto.mp4"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", FONTE, "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
segs, info = m.transcribe(np.frombuffer(pcm, dtype=np.float32), language="pt", word_timestamps=True, beam_size=5,
                          vad_filter=False, condition_on_previous_text=False)
W, linhas = [], []
for s in segs:
    for w in s.words:
        W.append([round(w.start, 3), round(w.end, 3), w.word, round(w.probability, 3)])
    linha = f"[{s.start:7.2f}–{s.end:7.2f}] {s.text.strip()}"
    print(linha, flush=True)
    linhas.append(linha)
json.dump(W, open("_tmp/words_large-v3.json", "w"), ensure_ascii=False, indent=0)
open("_tmp/texto_large-v3.txt", "w").write("\n".join(linhas) + "\n")
