"""Reel "Tudo que fizemos de graça em Paris em um dia" · REV2.

Muda em relação à REV1 (pedidos do Diego, 03/12/2026):
1. "Coloque um take de 3 s da CTA no final": CTA do DS V2 (placa "SALVA PRA VIAGEM / PRIMEIRO DIA" + módulo de seta,
   posição fixa do DS, Chegada e clack), 3 s, depois da torre brilhando. Fundo: a torre acesa vista da ponte de
   Bir-Hakeim (IMG_3151, 19:47), com o recorte 9:16 deslocado para a torre ficar à direita, inteira, ao lado da placa:
   a seta aponta para ela. Testados e descartados: o selfie do gancho (no 1º segundo a placa cobria o rosto do Diego),
   os selfies IMG_2764 e IMG_2780 (rostos na altura da placa) e a torre centralizada (a placa cobria o meio dela).
2. "Melhore o take da torre Eiffel, ela passa muito rápida, sem estar centralizada": o Trocadéro da REV1 (IMG_2785) era
   uma panorâmica em que a torre entrava pela direita. Troca pelo IMG_2794, do mesmo lugar, câmera parada e torre no
   centro do quadro do começo ao fim.

O resto é a REV1 (../scripts/reel.py): mesmos cortes e tempos, cor da filmagem (HEVC 10 bits HLG / BT.2020), sem texto
gravado. A placa vem do Remotion (composição CtaPlacaParis, fundo transparente, sRGB) e é convertida para HLG aqui:
sRGB → linear BT.709 → linear BT.2020 → branco SDR no nível de referência HLG (75% do sinal, ITU-R BT.2408) → OETF HLG
→ Y'CbCr BT.2020 de 10 bits, e composta com o alfa sobre o plano. O som é só o clack da placa (o Diego põe a música).

Rodar de dentro de reels/paris-gratis/:
    (cd ../../design-system/remotion && npx remotion render CtaPlacaParis ../../reels/paris-gratis/_tmp/rev2/cta.mov \
        --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --audio-codec=pcm-16)
    python3 scripts/reel_rev2.py
"""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import reel as r1  # noqa: E402

FPS, W, H = r1.FPS, r1.W, r1.H
REV = "rev2"
TMP = "_tmp/rev2"
r1.TMP = TMP
CTA_MOV = f"{TMP}/cta.mov"

TROCA = {"trocadero": ("trocadero", "IMG_2794.MOV", 0.30, 75, 0.50, False, "Trocadéro (vista da Torre Eiffel) | 0 euros")}
CORTES = [TROCA.get(c[0], c) for c in r1.CORTES]
CTA = ("cta", "IMG_3151.MOV", 2.60, 90, 0.40, False, "(CTA do DS: SALVA PRA VIAGEM / PRIMEIRO DIA →)")


M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)


def placa_hlg(quadro):
    """Um quadro da placa (RGBA 16 bits, sRGB) → Y, Cb·α, Cr·α (10 bits, HLG/BT.2020), α cheio e α 4:2:0."""
    a = quadro.astype(np.float32) / 65535.0
    rgb, alfa = a[..., :3], a[..., 3]
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    lin = np.clip(lin @ M709_2020.T, 0, 1)
    a_, b_, c_ = 0.17883277, 0.28466892, 0.55991073
    e = lin * 0.2647  # branco SDR → 75% do sinal HLG (BT.2408)
    sinal = np.where(e <= 1 / 12, np.sqrt(3 * np.maximum(e, 0)), a_ * np.log(np.maximum(12 * e - b_, 1e-6)) + c_)
    r, g, b = sinal[..., 0], sinal[..., 1], sinal[..., 2]
    y = 0.2627 * r + 0.6780 * g + 0.0593 * b
    cb, cr = (b - y) / 1.8814, (r - y) / 1.4746
    sub = lambda p: p.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))  # noqa: E731
    return 64 + 876 * y, sub((512 + 896 * cb) * alfa), sub((512 + 896 * cr) * alfa), alfa, sub(alfa)


def corte_cta():
    nome, arq, t0, nq, fx, girar, _ = CTA
    y, u, v = r1.ler_quadros(f"fonte/{arq}", t0, nq, fx, girar)
    corr, tremor = r1.estabilizar(y)
    leitor = subprocess.Popen(["ffmpeg", "-v", "error", "-i", CTA_MOV, "-frames:v", str(nq), "-f", "rawvideo", "-pix_fmt", "rgba64le", "-"],
                              stdout=subprocess.PIPE)
    tam = W * H * 4 * 2
    mx, my = (r1.WM - W) // 2, (r1.HM - H) // 2
    saida = bytearray()
    for i in range(nq):
        ox = int(round((mx - corr[i, 0]) / 2) * 2)
        oy = int(round((my - corr[i, 1]) / 2) * 2)
        yy = y[i, oy:oy + H, ox:ox + W].astype(np.float32)
        uu = u[i, oy // 2:oy // 2 + H // 2, ox // 2:ox // 2 + W // 2].astype(np.float32)
        vv = v[i, oy // 2:oy // 2 + H // 2, ox // 2:ox // 2 + W // 2].astype(np.float32)
        PY, PCb, PCr, A, A2 = placa_hlg(np.frombuffer(leitor.stdout.read(tam), dtype="<u2").reshape(H, W, 4))
        yy = PY * A + yy * (1 - A)
        uu = PCb + uu * (1 - A2)  # PCb já vem multiplicado pelo alfa
        vv = PCr + vv * (1 - A2)
        for p in (yy, uu, vv):
            saida += np.clip(np.rint(p), 0, 1023).astype("<u2").tobytes()
    leitor.wait()
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS),
                        *r1.COR, "-i", "-", *r1.X265, f"{TMP}/{nome}.mp4"], input=bytes(saida), capture_output=True)
    if p.returncode:
        sys.exit(p.stderr.decode()[-1500:])
    print(f"  {nome:13} {arq:13} {t0:6.2f} s + {nq} quadros · tremor {tremor:4.1f} px/quadro · placa composta")
    return round(tremor, 1)


def main():
    os.makedirs(REV, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(CTA_MOV):
        sys.exit(f"falta {CTA_MOV}: renderize a composição CtaPlacaParis (ver o cabeçalho)")
    print("cortes:")
    tempos, t = [], 0
    for nome, arq, t0, nq, fx, girar, txt in CORTES + [CTA]:
        tremor = corte_cta() if nome == "cta" else r1.corte(nome, arq, t0, nq, fx, girar)
        tempos.append({"id": nome, "fonte": arq, "entrada_s": t0, "de": round(t / FPS, 2), "ate": round((t + nq) / FPS, 2),
                       "texto": txt, "tremor_px_quadro": tremor})
        t += nq
    total = t / FPS
    ini_cta = tempos[-1]["de"]
    with open(f"{TMP}/lista.txt", "w") as f:
        for c in tempos:
            f.write(f"file '{c['id']}.mp4'\n")
    final = f"{REV}/reel_paris-gratis_{REV}.mp4"
    # áudio: silêncio + o áudio da placa (clack) a partir do início do CTA
    ms = int(round(ini_cta * 1000))
    r1.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/lista.txt", "-i", CTA_MOV,
           "-filter_complex", f"[1:a]aresample=48000,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "192k", "-ac", "2",
           "-t", f"{total:.3f}", "-movflags", "+faststart", final])
    with open(f"{REV}/tempos.json", "w") as f:
        json.dump({"duracao_s": round(total, 3), "cor": "HEVC 10 bits, HLG (arib-std-b67), BT.2020, igual aos brutos",
                   "som": "só o clack da placa do CTA (DS V2), a −6 dB da referência de −16 LUFS", "cortes": tempos},
                  f, ensure_ascii=False, indent=1)
    print(f"total {total:.2f} s → {final}")


if __name__ == "__main__":
    main()
