"""Filmagens em HDR, fiéis ao original (pedido do Diego, 30/11/2026: "deixe as filmagens o mais fiel ao real possível";
mesmo caminho do Reel de Bruges REV2, 23/11/2026): o sinal HLG 10 bits do iPhone (BT.2020, arib-std-b67) não passa por
nenhuma conversão de cor. Cada trecho só é girado, recortado em 9:16, estabilizado e reduzido para 1080 × 1920 a 30 qps.

Estabilização sem perder os 10 bits (o vidstab do ffmpeg converte para 8 bits): deslocamento global entre quadros por
correlação de fase numa cópia reduzida (270 × 480, cinza); trajetória acumulada menos a sua média móvel de 0,5 s = o balanço
da mão; a janela de recorte (90% do quadro) acompanha esse balanço com precisão de subpixel (OpenCV, quadro a quadro, em
uint16). O mesmo recorte faz o zoom do Mergulho no fim da cena, quando pedido.

Gráficos, fotos da internet e textos (SDR) entram no HLG pelo mapeamento de referência do ITU-R BT.2408 (branco SDR = 203 nits
= 75% do sinal HLG), como no Bruges REV2.
"""
import json
import os
import subprocess
import sys

import numpy as np

W_SRC, H_SRC = 2160, 3840  # quadro do iPhone já girado (retrato)
W, H = 1080, 1920
FPS = 30
MARGEM = 0.05  # a janela usa 90% do quadro: até 108 px (x) e 192 px (y) de folga na fonte 4K
SUAVE = 15  # quadros da média móvel (0,5 s)

TAGS_HLG = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
PRORES_HLG = ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-vendor", "apl0", *TAGS_HLG]
X265_HLG = [
    "-c:v", "libx265", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p10le", "-profile:v", "main10",
    "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error",
    *TAGS_HLG, "-tag:v", "hvc1",
]
SDR_PARA_HLG = "zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=arib-std-b67:m=bt2020nc:p=bt2020:r=tv:npl=203"
# Só para ver num monitor SDR (quadros de QA e versão _sdr): a conversão técnica do Reel de Roma (29/11/2026), Reinhard, npl 203.
HLG_PARA_SDR = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=reinhard:desat=0,zscale=t=bt709:m=bt709:r=tv")


def dims(arq):
    """Largura e altura do quadro já girado (retrato)."""
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                                   "-of", "json", arq], capture_output=True, text=True).stdout)["streams"][0]
    w, h = j["width"], j["height"]
    rot = 0
    for sd in j.get("side_data_list", []):
        rot = int(sd.get("rotation", 0))
    return (h, w) if abs(rot) == 90 else (w, h)


def _cinza(arq, ss, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.4f}", "-i", arq, "-frames:v", str(n), "-vf", "fps=30,scale=270:480,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, 480, 270).astype(np.float32)


def _movimento(fr):
    """Deslocamento do conteúdo entre quadros consecutivos (px da cópia 270 × 480)."""
    jan = np.outer(np.hanning(480), np.hanning(270))
    F = [np.fft.fft2((f - f.mean()) * jan) for f in fr]
    mv = [(0.0, 0.0)]
    for a, b in zip(F[:-1], F[1:]):
        r = a * np.conj(b)
        r /= np.abs(r) + 1e-9
        c = np.abs(np.fft.ifft2(r))
        y, x = np.unravel_index(c.argmax(), c.shape)
        # refino subpixel (parábola nos vizinhos)
        def sub(v, m, n):
            a0, a1, a2 = c[(y - 1) % 480, x] if n == 0 else c[y, (x - 1) % 270], c[y, x], c[(y + 1) % 480, x] if n == 0 else c[y, (x + 1) % 270]
            d = a0 - 2 * a1 + a2
            return v + (0.5 * (a0 - a2) / d if abs(d) > 1e-9 else 0.0)
        yy, xx = sub(y, 480, 0), sub(x, 270, 1)
        if yy > 240:
            yy -= 480
        if xx > 135:
            xx -= 270
        mv.append((-xx, -yy))  # a correlação mede o inverso do deslocamento do conteúdo
    return np.array(mv, dtype=np.float64)


def _media_movel(x, k):
    k = max(3, min(k, (len(x) // 2) * 2 - 1)) | 1
    pad = np.pad(x, (k // 2, k // 2), mode="edge")
    return np.convolve(pad, np.ones(k) / k, mode="valid")


def tremor(traj):
    res = traj - np.vstack([_media_movel(traj[:, i], SUAVE) for i in range(2)]).T
    return float(np.sqrt((np.diff(res, axis=0) ** 2).sum(axis=1).mean())) * 4  # px na escala 1080


def janelas(arq, ss, n, zoom_fim=None, foco=(0.5, 0.5), estabilizar=True):
    """Janela de recorte (x, y, largura) na fonte 4K para cada quadro, e o tremor antes/depois (px em 1080)."""
    fr = _cinza(arq, ss, n)
    if len(fr) < n:
        sys.exit(f"{arq}: só {len(fr)} de {n} quadros a partir de {ss:.2f} s")
    ws, hs = dims(arq)
    fator = ws / 270
    traj = np.cumsum(_movimento(fr), axis=0)
    liso = np.vstack([_media_movel(traj[:, i], SUAVE) for i in range(2)]).T if estabilizar else traj
    ofs = (traj - liso) * fator  # px da fonte
    w0 = ws * (1 - 2 * MARGEM)
    h0 = w0 * 16 / 9
    x0, y0 = (ws - w0) / 2, (hs - h0) / 2
    ox = np.clip(ofs[:, 0], -x0, x0)
    oy = np.clip(ofs[:, 1], -y0, y0)
    out = []
    for k in range(n):
        z = 1.0
        if zoom_fim:
            dur_q, z1 = zoom_fim
            p = (k - (n - dur_q)) / dur_q
            if p > 0:
                z = 1 + (z1 - 1) * p ** 3  # entra devagar e acelera até o corte
        w = w0 / z
        x = x0 + ox[k] + foco[0] * (w0 - w)
        y = y0 + oy[k] + foco[1] * (h0 - w * 16 / 9)
        out.append((x, y, w))
    aplicado = np.vstack([ox, oy]).T / fator  # o que a janela compensou (px da cópia)
    return out, tremor(traj), tremor(traj - aplicado)


def trecho_hlg(arq, ss, n, saida, zoom_fim=None, foco=(0.5, 0.5), estabilizar=True):
    """Trecho HLG 10 bits, 1080 × 1920, estabilizado; sem conversão de cor. Retorna o tremor antes/depois."""
    import cv2

    jan, ta, td = janelas(arq, ss, n, zoom_fim, foco, estabilizar)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.4f}", "-i", arq, "-frames:v", str(n), "-vf", "fps=30",
                            "-pix_fmt", "yuv420p10le", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}", "-r", str(FPS),
                            *TAGS_HLG, "-i", "-", *PRORES_HLG, saida], stdin=subprocess.PIPE)
    ws, hs = dims(arq)
    ny, nc = ws * hs, (ws // 2) * (hs // 2)
    tam = (ny + 2 * nc) * 2
    for k in range(n):
        buf = dec.stdout.read(tam)
        if len(buf) < tam:
            sys.exit(f"{arq}: faltaram quadros na decodificação ({k}/{n})")
        a = np.frombuffer(buf, dtype=np.uint16)
        Y = a[:ny].reshape(hs, ws)
        U = a[ny:ny + nc].reshape(hs // 2, ws // 2)
        V = a[ny + nc:].reshape(hs // 2, ws // 2)
        x, y, w = jan[k]
        s = W / w
        planos = []
        for P, f in ((Y, 1), (U, 2), (V, 2)):
            pw, ph = round(P.shape[1] * s), round(P.shape[0] * s)
            peq = cv2.resize(P, (pw, ph), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            M = np.float32([[1, 0, -x * s / f], [0, 1, -y * s / f]])
            planos.append(cv2.warpAffine(peq, M, (W // f, H // f), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        enc.stdin.write(b"".join(p.astype(np.uint16).tobytes() for p in planos))
    enc.stdin.close()
    dec.stdout.close()
    dec.wait()
    if enc.wait() != 0:
        sys.exit(f"falhou a codificação de {saida}")
    return ta, td


def preto_hlg(n, saida):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}", "-frames:v", str(n),
                    *PRORES_HLG, saida], check=True)


def juntar(partes, saida):
    lista = saida + ".txt"
    with open(lista, "w") as f:
        f.writelines(f"file '{p}'\n" for p in partes)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", saida], check=True)


def compor(base, graficos, audio_af, saida):
    """Base HLG (filmagens) + camada de gráficos com alfa (SDR → HLG, BT.2408) → HEVC Main10 HLG, tag hvc1."""
    fc = (f"[1:v]{SDR_PARA_HLG},format=yuva444p10le[g];"
          "[0:v][g]overlay=format=yuv444p10:alpha=straight:eof_action=pass,format=yuv420p10le[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", graficos, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                    *X265_HLG, "-af", audio_af, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", saida], check=True)
