"""Reel "Ir pra Florença é muito caro" · REV3 · texto gravado na imagem, sem sombra.

REV3 (pedidos do Diego de 15/12/2026): lê a imagem nova da REV3 (`reel_rev3.py`: gancho novo, Davi e pôr do sol na
Piazzale). O último lugar passa a ser "Pôr do sol na / Piazzale Michelangelo · 0 euros": entra com o Davi (25,5 s),
continua sobre o pôr do sol (28,0 s) e sai quando entra a CTA (31,0 s); antes havia 3 s sem texto. Texto sem sombra,
como na REV2.

REV2 (pedido do Diego, 15/12/2026: "tire essa sombra da legenda, fica estranho"): é a REV1 sem a sombra preta
desfocada atrás das letras. O contorno preto continua. Imagem, cortes, textos, tamanhos e tempos são os da REV1.

Padrão herdado da REV1:

Mesmo padrão de texto do Reel de Amsterdam na REV6 (`reels/amsterdam-gratis/scripts/texto_rev6.py`, padrão do Diego de
14/12/2026), adaptado a Florença:
- uma família só em todos os textos: Montserrat (variável, Google Fonts, OFL, em `fontes_texto/`);
- gancho: ExtraBold, caixa alta, 84 px, entrelinha apertada, branco com contorno preto (sem sombra desde a REV2);
  linha secundária SemiBold 44 px. "FLORENÇA" é feminino: "É MUITO CARA...";
- nome de cada lugar: ExtraBold 62 px; "0 euros": ExtraBold 72 px em Amarelo Chegada #FFC21A
  (tokens V2, color.signal.500), exceção deste formato registrada no QA;
- CTA: "Salva pra sua viagem" e "Segue @primeirodiaem" em ExtraBold 62 px; última linha SemiBold 40 px;
- tudo centrado em x 540 (W / 2), linhas de até 808 px, dentro de x 72–944 e y 256–1440; sem caixa nem fundo;
- cada texto entra e sai no corte da própria imagem; na REV1 e na REV2 não havia texto de 28 a 31 s; na REV3 o pôr do
  sol na Piazzale fica até a CTA.

Imagem: lida de `_tmp/rev3/reel_florenca-gratis_rev3_sem_texto.mp4` (gerado por `reel_rev3.py`) e regravada com os
mesmos parâmetros (HEVC 10 bits, HLG, BT.2020). O texto é desenhado em sRGB e convertido para HLG pela ITU-R BT.2408
(branco gráfico = 203 cd/m², 75% do sinal HLG), para o branco do texto não estourar no HDR. A cor das imagens não muda.

Rodar de dentro de reels/florenca-gratis/:
    python3 scripts/texto_rev3.py
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
W, H = 1080, 1920
REV = "rev3"
BASE = "_tmp/rev3/reel_florenca-gratis_rev3_sem_texto.mp4"
DURACAO = 34.0
FONTE = "fontes_texto/Montserrat[wght].ttf"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

BRANCO = (255, 255, 255)
AMARELO = (0xFF, 0xC2, 0x1A)  # Amarelo Chegada, tokens V2 color.signal.500
PRETO = (0, 0, 0)

# Zona segura do DS V2 (x 72–944 · y 256–1440). Tudo centrado no canvas (x 540, CLAUDE.md 6). Linha de no máximo 808 px:
# centrada em 540, termina em x 944, o limite direito da zona segura (CLAUDE.md, Pendência 13).
CX = W // 2
LARG_MAX = 808
BASE_Y = 1390  # base dos blocos de lugar e da CTA: acima da interface do Instagram (y 1440–1920)

# estilos: peso, tamanho (px), cor, contorno (px)
GANCHO = ("ExtraBold", 84, BRANCO, 7)
GANCHO_2 = ("SemiBold", 44, BRANCO, 4)
LUGAR = ("ExtraBold", 62, BRANCO, 5)
VALOR = ("ExtraBold", 72, AMARELO, 6)
CTA = ("ExtraBold", 62, BRANCO, 5)
CTA_3 = ("SemiBold", 40, BRANCO, 4)
ENTRELINHA = {"ExtraBold": 0.98, "SemiBold": 1.1}  # gancho com entrelinha apertada

# (de, até, blocos, âncora): âncora "topo" = y do topo do bloco; "base" = y da base do bloco
TEXTOS = [
    # topo do bloco em y 290: acima da cabeça de quem anda (vem em direção à câmera; cabeça em y ≥ 700 no fim)
    (0.0, 3.0, [(GANCHO, "AH, MAS\nFLORENÇA\nÉ MUITO CARA..."), (GANCHO_2, "Olha quanto custa ver isso:")], ("topo", 290)),
]
LUGARES = [
    (3.0, "Duomo de Florença", "0 euros"),
    (5.5, "Ponte Vecchio", "0 euros"),
    (8.0, "Piazza della Signoria", "0 euros"),
    (10.5, "Duomo por dentro", "0 euros"),
    (13.0, "Loggia dei Lanzi", "0 euros"),
    (15.5, "Pôr do sol no Arno", "0 euros"),
    (18.0, "Campanário de Giotto\n(por fora)", "0 euros"),
    (20.5, "Rampas do Poggi", "0 euros"),
    (23.0, "Palazzo Vecchio\n(por fora)", "0 euros"),
    (25.5, "Pôr do sol na\nPiazzale Michelangelo", "0 euros"),
]
for de, nome, valor in LUGARES:
    # o pôr do sol na Piazzale entra com o Davi e fica até a CTA (31,0 s), atravessando o corte de 28,0 s (REV3)
    ate = 31.0 if de == 25.5 else de + 2.5
    TEXTOS.append((de, ate, [(LUGAR, nome), (VALOR, valor)], ("base", BASE_Y)))
TEXTOS.append((31.0, 34.0, [(CTA, "Salva pra sua viagem"), (CTA, "Segue @primeirodiaem"),
                            (CTA_3, "Toda cidade tem um primeiro dia.")], ("base", BASE_Y)))

_fontes = {}


def fonte(peso, tam):
    if (peso, tam) not in _fontes:
        f = ImageFont.truetype(FONTE, tam)
        f.set_variation_by_name(peso)
        _fontes[(peso, tam)] = f
    return _fontes[(peso, tam)]


def quebrar(txt, f, contorno):
    """Quebra em linhas de no máximo LARG_MAX px (largura pela métrica da fonte, com o contorno); "\n" força a quebra."""
    linhas = []
    for parte in txt.split("\n"):
        atual = ""
        for p in parte.split():
            t = f"{atual} {p}".strip()
            if f.getlength(t) + 2 * contorno <= LARG_MAX or not atual:
                atual = t
            else:
                linhas.append(atual)
                atual = p
        linhas.append(atual)
    for l in linhas:
        if f.getlength(l) + 2 * contorno > LARG_MAX:
            sys.exit(f"linha larga demais: {l!r}")
    return linhas


def camada(blocos, ancora):
    """Desenha um bloco de texto centrado em x 540; devolve RGBA 1080 × 1920 e as medidas de cada linha."""
    linhas = []
    for (peso, tam, cor, cont), txt in blocos:
        f = fonte(peso, tam)
        for i, l in enumerate(quebrar(txt, f, cont)):
            linhas.append((l, f, cor, cont, round(tam * ENTRELINHA[peso]), i == 0))
    # espaço entre blocos: 0,25 do tamanho da linha seguinte
    alt = sum(passo for *_, passo, _ in linhas) + sum(round(f.size * 0.25) for (_, f, _, _, _, novo) in linhas[1:] if novo)
    y = ancora[1] if ancora[0] == "topo" else ancora[1] - alt
    texto = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(texto)
    medidas = []
    for n, (l, f, cor, cont, passo, novo) in enumerate(linhas):
        if n and novo:
            y += round(f.size * 0.25)
        # âncora "ms": meio horizontal na linha de base; a base fica a 0,80 do passo (caixa alta + acentos cabem)
        yb = y + round(passo * 0.80)
        dt.text((CX, yb), l, font=f, fill=cor + (255,), anchor="ms", stroke_width=cont, stroke_fill=PRETO + (255,))
        x0, y0, x1, y1 = dt.textbbox((CX, yb), l, font=f, anchor="ms", stroke_width=cont)
        medidas.append({"linha": l, "x": [x0, x1], "y": [y0, y1], "px": f.size})
        y += passo
    # REV2: sem sombra desfocada; só o texto com o contorno preto
    return texto, medidas


def srgb_para_hlg_yuv(rgba):
    """RGBA sRGB 8 bits → Y, U, V (10 bits, BT.2020 não constante, faixa limitada, HLG) e alfa, pela BT.2408."""
    a = rgba[..., 3].astype(np.float32) / 255
    c = rgba[..., :3].astype(np.float32) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)  # 709 → 2020
    disp = (lin @ m.T).clip(0) * (203 / 1000)  # branco gráfico a 203 cd/m² num monitor HLG de 1000 cd/m²
    yd = disp @ np.array([0.2627, 0.6780, 0.0593], np.float32)
    cena = disp * np.where(yd > 0, yd, 1)[..., None] ** ((1 - 1.2) / 1.2)  # OOTF inversa (gama 1,2)
    ca, cb, cc = 0.17883277, 0.28466892, 0.55991073
    e = np.where(cena <= 1 / 12, np.sqrt(3 * cena), ca * np.log(np.maximum(12 * cena - cb, 1e-6)) + cc)
    yy = e @ np.array([0.2627, 0.6780, 0.0593], np.float32)
    u = (e[..., 2] - yy) / 1.8814
    v = (e[..., 0] - yy) / 1.4746
    return 64 + 876 * yy, 512 + 896 * u, 512 + 896 * v, a


def preparar(rgba):
    """Pré-calcula Y/U/V/alfa só na caixa do texto (com alinhamento par para o 4:2:0)."""
    arr = np.asarray(rgba)
    ys, xs = np.nonzero(arr[..., 3])
    y0, y1 = ys.min() // 2 * 2, (ys.max() // 2 + 1) * 2
    x0, x1 = xs.min() // 2 * 2, (xs.max() // 2 + 1) * 2
    yy, u, v, a = srgb_para_hlg_yuv(arr[y0:y1, x0:x1])
    a2 = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean(axis=(1, 3))
    # cromas pela média ponderada pelo alfa em cada bloco 2 × 2
    def croma(c):
        s = (c * a).reshape(a2.shape[0], 2, a2.shape[1], 2).sum(axis=(1, 3))
        return np.where(a2 > 0, s / np.maximum(a2 * 4, 1e-6), 512)
    return {"caixa": (x0, y0, x1, y1), "y": yy, "u": croma(u), "v": croma(v), "a": a, "a2": a2}


def aplicar(quadro, cam):
    x0, y0, x1, y1 = cam["caixa"]
    yp = quadro[: W * H].reshape(H, W)
    up = quadro[W * H: W * H * 5 // 4].reshape(H // 2, W // 2)
    vp = quadro[W * H * 5 // 4:].reshape(H // 2, W // 2)
    r = yp[y0:y1, x0:x1].astype(np.float32)
    yp[y0:y1, x0:x1] = np.rint(cam["a"] * cam["y"] + (1 - cam["a"]) * r)
    for p, c in ((up, cam["u"]), (vp, cam["v"])):
        r = p[y0 // 2:y1 // 2, x0 // 2:x1 // 2].astype(np.float32)
        p[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = np.rint(cam["a2"] * c + (1 - cam["a2"]) * r)


def main():
    os.makedirs(f"{REV}/qa_frames", exist_ok=True)
    camadas, registro = [], []
    for de, ate, blocos, ancora in TEXTOS:
        rgba, med = camada(blocos, ancora)
        for m in med:
            if m["x"][0] < 72 or m["x"][1] > 944 or m["y"][0] < 256 or m["y"][1] > 1440:
                sys.exit(f"fora da zona segura: {m}")
        camadas.append((round(de * FPS), round(ate * FPS), preparar(rgba)))
        registro.append({"de": de, "ate": ate, "linhas": med})
        rgba.save(f"{REV}/qa_frames/texto_{de:04.1f}.png")
    n = round(DURACAO * FPS)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"],
                           stdout=subprocess.PIPE)
    final = f"{REV}/reel_florenca-gratis_{REV}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}",
                            "-r", str(FPS), *COR, "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                            "-map", "0:v", "-map", "1:a", *X265, "-c:a", "aac", "-b:a", "128k", "-t", f"{DURACAO:.3f}",
                            "-movflags", "+faststart", final], stdin=subprocess.PIPE)
    tam = W * H * 3 // 2 * 2
    for i in range(n):
        buf = dec.stdout.read(tam)
        if len(buf) < tam:
            sys.exit(f"a imagem sem texto acabou no quadro {i}")
        q = np.frombuffer(buf, dtype="<u2").copy()
        for a, b, cam in camadas:
            if a <= i < b:
                aplicar(q, cam)
        enc.stdin.write(q.astype("<u2").tobytes())
    enc.stdin.close()
    if enc.wait() or dec.wait():
        sys.exit("ffmpeg falhou")
    with open(f"{REV}/textos.json", "w") as f:
        json.dump({"base": BASE, "fonte": "Montserrat (variável, Google Fonts, OFL)", "cor_destaque": "#FFC21A",
                   "textos": registro}, f, ensure_ascii=False, indent=1)
    print(f"{final}: {n} quadros, {len(TEXTOS)} textos")


if __name__ == "__main__":
    main()
