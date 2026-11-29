"""Recorte do Diego (tela verde sem fundo verde): RobustVideoMatting ResNet50 (ONNX, CPU), como no Reel de Florença.
Monta UMA faixa do Diego já na linha do tempo do Reel: para cada trecho de _tmp/trechos.json (os mesmos cortes da voz),
lê a tomada a partir da entrada, a 30 qps, tira o fundo e grava os quadros em sequência → public/diego.webm (VP9 com alfa).
Antes de cada tomada roda 0,5 s de aquecimento (o modelo é recorrente: a máscara estabiliza depois de alguns quadros);
esses quadros não entram. Também mede, por trecho, onde está a cabeça (topo e centro, pela máscara) → _tmp/diego.json,
que a composição usa para deixar a cabeça do mesmo tamanho e na mesma posição em todas as tomadas.
Uso (de dentro de reels/roma-dicas/): python3 scripts/recorte.py   (RVM_ONNX aponta o modelo; padrão /tmp/claude-0/modelos/rvm_resnet50_fp32.onnx)
Modelo: https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx (GPL-3.0; só a ferramenta, não vai no vídeo)"""
import json, os, subprocess, sys
import numpy as np
import onnxruntime as ort

MODELO = os.environ.get("RVM_ONNX", "/tmp/claude-0/modelos/rvm_resnet50_fp32.onnx")
W, H, FPS = 720, 1280, 30
AQUEC = 0.5
tre = json.load(open("_tmp/trechos.json"))
so = ort.SessionOptions(); so.intra_op_num_threads = 4
s = ort.InferenceSession(MODELO, so, providers=["CPUExecutionProvider"])
os.makedirs("public", exist_ok=True)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-deadline", "good",
                        "-cpu-used", "4", "-auto-alt-ref", "0", "public/diego.webm"], stdin=subprocess.PIPE)
medidas, total, fonte_ant, rec = [], 0, None, None
dr = np.array([0.25], np.float32)


def roda(f):
    global rec
    x = (f.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    fgr, pha, *rec = s.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
    return fgr, pha


for t in tre:
    nova = t["fonte"] != fonte_ant
    ini = max(0.0, t["in"] - AQUEC) if nova else t["in"]
    pre = int(round((t["in"] - ini) * FPS))
    if nova:
        rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ini:.3f}", "-i", f"fonte/{t['fonte']}", "-an",
                            "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24", "-frames:v", str(pre + t["quadros"]),
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    alfas, k = [], 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        fgr, pha = roda(f)
        k += 1
        if k <= pre:
            continue
        a = np.clip(pha[0, 0], 0, 1)
        fg = (np.clip(fgr[0].transpose(1, 2, 0), 0, 1) * 255).astype(np.uint8)
        enc.stdin.write(np.dstack([fg, (a * 255).astype(np.uint8)]).tobytes())
        if (k - pre) % 6 == 1:
            alfas.append(a > 0.5)
    dec.wait()
    n = k - pre
    if n < t["quadros"]:  # a tomada acabou antes (não deve acontecer): repete o último quadro para não dessincronizar
        print(f"  aviso: {t['trecho']} tem {n} de {t['quadros']} quadros")
        for _ in range(t["quadros"] - n):
            enc.stdin.write(np.dstack([fg, (a * 255).astype(np.uint8)]).tobytes())
    m = np.mean(alfas, axis=0) > 0.5  # máscara média do trecho
    linhas = np.where(m.any(axis=1))[0]
    topo = int(linhas[0])
    faixa = m[topo + int(0.03 * H): topo + int(0.09 * H)]  # a cabeça, logo abaixo do topo
    cols = np.where(faixa.any(axis=0))[0]
    medidas.append({"trecho": t["trecho"], "fonte": t["fonte"], "inicio": t["inicio"], "quadros": t["quadros"],
                    "topo_cabeca": round(topo / H, 4), "centro_cabeca": round(float(cols.mean()) / W, 4),
                    "largura_cabeca": round(float(cols[-1] - cols[0]) / W, 4)})
    total += t["quadros"]; fonte_ant = t["fonte"]
    print(f"  {t['trecho']:6} {t['fonte']:14} {t['quadros']:4} quadros · cabeça: topo {topo / H:.3f}, centro {cols.mean() / W:.3f}, largura {(cols[-1] - cols[0]) / W:.3f}", flush=True)
enc.stdin.close(); enc.wait()
json.dump({"largura": W, "altura": H, "quadros": total, "trechos": medidas}, open("_tmp/diego.json", "w"), indent=1)
print(f"public/diego.webm: {total} quadros ({total / FPS:.2f} s)")
