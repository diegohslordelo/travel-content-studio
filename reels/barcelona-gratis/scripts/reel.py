"""Reel "Ir pra Barcelona é muito caro" (sem fala, sem música, sem texto gravado).

O texto entra no app Edits, com as fontes dele (pedido do Diego, 01/12/2026). Este script monta só a imagem e o som:
gancho + 9 cortes de 2,5 s, recorte 9:16, HLG → SDR (Möbius, só técnico), estabilização do recorte e o `keen` no fim do gancho.

Rodar de dentro de reels/barcelona-gratis/:
    python3 scripts/reel.py
"""
import json
import os
import subprocess
import sys

FPS = 30
W, H = 1080, 1920
REV = "rev1"
TM = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
KEEN = "../../design-system/sons/externos/keen.wav"
KEEN_PICO = 0.96  # s do arquivo (CLAUDE.md, 12)
KEEN_DB = -8.0    # nível de trabalho sem voz no vídeo; calibrar na escuta

# fonte, entrada (s), duração (s), foco x (0–1) no quadro horizontal; None = já vertical
CORTES = [
    ("gancho",      "IMG_0781.MOV",     4.00, 2.5, 0.52, "Ir pra Barcelona é muito caro"),
    ("sagrada",     "vlog_sparse.mov", 1572.80, 2.5, 0.42, "Vista da Sagrada Família | 0 euros"),
    ("montjuic",    "IMG_0584.MOV",     1.00, 2.5, 0.50, "Montjuïc | 0 euros"),
    ("barceloneta", "IMG_0690_2.MOV",  15.00, 2.5, 0.62, "Barceloneta | 0 euros"),
    ("arco",        "IMG_0778.MOV",     0.05, 2.5, None, "Arco do Triunfo | 0 euros"),
    ("cidadela",    "IMG_0723.MOV",     4.50, 2.5, 0.45, "Parque da Cidadela | 0 euros"),
    ("rambla",      "IMG_1032-1.MOV",   0.30, 2.5, None, "La Rambla | 0 euros"),
    ("beijo",       "IMG_0899.MOV",     0.00, 2.5, None, "Muro do Beijo | 0 euros"),
    ("catedral",    "IMG_0912.MOV",     0.80, 2.5, None, "Catedral de Barcelona (por fora) | 0 euros"),
    ("batllo",      "IMG_1086.MOV",     0.50, 37 / 30, None, "Casa Batlló e Casa Milà (por fora) | 0 euros"),
    ("mila",        "IMG_1099.MOV",     2.00, 1.25, None, ""),
]


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(" ".join(cmd) + "\n" + r.stderr[-2000:])
    return r


def info(arq):
    r = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration",
            "-of", "json", arq])
    j = json.loads(r.stdout)
    s = j["streams"][0]
    rot = next((abs(int(d.get("rotation", 0))) for d in s.get("side_data_list", []) if "rotation" in d), 0)
    w, h = s["width"], s["height"]
    if rot in (90, 270):
        w, h = h, w
    return w, h, float(j["format"]["duration"])


def corte(nome, arq, t0, dur, fx):
    src = f"fonte/{arq}"
    w, h, total = info(src)
    nq = round(dur * FPS)
    if arq != "vlog_sparse.mov" and t0 + dur > total - 0.05:
        sys.exit(f"{nome}: {t0}+{dur} s passa do fim do plano ({total:.2f} s)")
    if w > h:  # horizontal: recorte 9:16 no foco
        cw = round(h * W / H); cw -= cw % 2
        x0 = int(min(max(0, fx * w - cw / 2), w - cw))
        crop = f"crop={cw}:{h}:{x0}:0,"
    else:
        crop = ""
    os.makedirs("_tmp", exist_ok=True)
    base = f"{TM},{crop}scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1"
    trf = f"_tmp/{nome}.trf"
    # estabilização do recorte (2 passes); zoom fixo de 4% esconde a borda
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf",
        f"{base},vidstabdetect=shakiness=5:accuracy=15:result={trf}", "-f", "null", "-"])
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf",
        f"{base},vidstabtransform=input={trf}:smoothing=20:zoom=4:optzoom=0:interpol=bicubic,unsharp=5:5:0.4",
        "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", f"_tmp/{nome}.mp4"])
    print(f"  {nome:12} {arq:16} {t0:8.2f}–{t0 + dur:8.2f} s  {nq} quadros")
    return nq


def main():
    os.makedirs(REV, exist_ok=True)
    print("cortes:")
    tempos, t = [], 0
    for nome, arq, t0, dur, fx, txt in CORTES:
        nq = corte(nome, arq, t0, dur, fx)
        tempos.append((nome, t / FPS, (t + nq) / FPS, txt))
        t += nq
    total = t / FPS
    with open("_tmp/lista.txt", "w") as f:
        for nome, *_ in CORTES:
            f.write(f"file '{nome}.mp4'\n")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "_tmp/lista.txt", "-c", "copy", "_tmp/imagem.mp4"])

    # som: só o keen, com o pico no corte gancho → Sagrada
    corte_s = tempos[0][2]
    ini = corte_s - KEEN_PICO
    saida = f"{REV}/reel_barcelona-gratis_{REV}.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-i", "_tmp/imagem.mp4", "-i", KEEN, "-filter_complex",
        f"[1:a]aresample=48000,volume={KEEN_DB}dB,adelay={int(ini * 1000)}:all=1,apad,atrim=0:{total:.3f}[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", saida])
    sh(["ffmpeg", "-v", "error", "-y", "-i", saida, "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "26", "-preset", "fast",
        "-c:a", "aac", "-b:a", "96k", f"{REV}/reel_barcelona-gratis_{REV}_previa.mp4"])
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump({"duracao_s": round(total, 3), "keen_inicio_s": round(ini, 3), "keen_pico_s": round(corte_s, 3),
                   "cortes": [{"id": n, "de": round(a, 2), "ate": round(b, 2), "texto": x} for n, a, b, x in tempos]}, f, ensure_ascii=False, indent=1)
    print(f"total {total:.2f} s · keen {ini:.2f} s (pico {corte_s:.2f} s) → {saida}")


if __name__ == "__main__":
    main()
