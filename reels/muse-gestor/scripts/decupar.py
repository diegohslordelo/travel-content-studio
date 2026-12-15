"""Decupagem SÓ entre tomadas (pedido do Diego): cada tomada entra inteira, da 1ª à última palavra (folga edicao.pre/pos),
cortada em quadro inteiro (30 qps) para a boca ficar em sincronia; as tomadas se emendam sem espaço além da folga.
Vídeo: só a conversão técnica HDR (HLG, iPhone) → SDR que o Diego aprovou no Reel da Disney (Reinhard, npl 203); nada de cor.
Uso (de dentro de reels/muse-gestor/): python3 scripts/decupar.py
Saídas: public/diego.mp4 (vídeo decupado, mudo) · _tmp/voz_bruta.wav (48 kHz) · _tmp/trechos.json"""
import json, math, subprocess
d = json.load(open("edicao.json"))
FPS = d["fps"]
TM = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
trechos, t_reel = [], 0.0
for tk in d["tomadas"]:
    a = max(tk["corte_video"][0], tk["fala"][0] - d["pre"])
    b = min(tk["corte_video"][1], tk["fala"][1] + d["pos"])
    qa, qb = math.floor(a * FPS + 1e-6), math.ceil(b * FPS - 1e-6)
    trechos.append({"id": tk["id"], "q0": qa, "q1": qb, "src0": qa / FPS, "src1": qb / FPS, "reel0": t_reel, "dur": (qb - qa) / FPS})
    t_reel += (qb - qa) / FPS
json.dump(trechos, open("_tmp/trechos.json", "w"), indent=1)
# vídeo: um único select por número de quadro (sem bufferizar trechos), em quadros inteiros
sel = "+".join(f"between(n,{t['q0']},{t['q1'] - 1})" for t in trechos)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "fonte/diego.mp4", "-vf", f"select='{sel}',setpts=N/{FPS}/TB,{TM}",
                "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "public/diego.mp4"], check=True)
# áudio: mesmos trechos, 48 kHz mono, emenda com fade curto dentro da folga (silêncio)
import numpy as np, soundfile as sf
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "fonte/diego.mp4", "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_f32le",
                "_tmp/diego48k.wav"], check=True)
x, sr = sf.read("_tmp/diego48k.wav", dtype="float64")
nf = int(d["audio"]["emenda_ms"] / 1000 * sr)
partes = []
for t in trechos:
    n0 = round(t["q0"] * sr / FPS); n1 = round(t["q1"] * sr / FPS)
    seg = x[n0:n1].copy()
    if len(seg) < n1 - n0: seg = np.pad(seg, (0, n1 - n0 - len(seg)))
    r = np.linspace(0, 1, nf); seg[:nf] *= r; seg[-nf:] *= r[::-1]
    partes.append(seg)
sf.write("_tmp/voz_bruta.wav", np.concatenate(partes), sr, subtype="PCM_24")
for t in trechos:
    print(f"{t['id']}: fonte {t['src0']:.3f}–{t['src1']:.3f} → Reel {t['reel0']:.3f}–{t['reel0'] + t['dur']:.3f} ({t['dur']:.2f} s)")
print(f"total {t_reel:.3f} s")
