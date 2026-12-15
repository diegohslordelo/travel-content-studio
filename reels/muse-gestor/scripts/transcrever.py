"""Transcreve a gravação do Diego com tempo por palavra (faster-whisper large-v3).
Uso: python3 scripts/transcrever.py   (de dentro de reels/muse-gestor/)"""
import json
import soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
segs, info = m.transcribe(sf.read("_tmp/diego16k.wav", dtype="float32")[0], language="pt", word_timestamps=True,
                          vad_filter=False, beam_size=5,
                          initial_prompt="Muse, agente pessoal de IA da Meta, gestor de viagens, cotação, PDF, Amsterdam.")
out = []
for s in segs:
    out.append({"start": s.start, "end": s.end, "text": s.text,
                "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}", flush=True)
json.dump(out, open("_tmp/transcricao.json", "w"), ensure_ascii=False, indent=1)
