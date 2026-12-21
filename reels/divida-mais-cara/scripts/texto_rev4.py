"""Reel "A dívida mais cara do mundo" · REV4 · texto gravado na imagem e áudio.

REV4 (Diego, 21/12/2026: "mande com um gancho mais forte... é o gancho visual"): igual à REV3, que não muda, mas a
abertura (0–5,40 s) troca o canal de Amsterdam pelos dois gritando de braços para cima na Big Thunder
(IMG_4525 a partir de 27,0 s).

REV3 (Diego, 21/12/2026: "no final você cortou um pouquinho antes"): igual à REV2, que não muda, mas termina em
59,30 s, o fim real do áudio original (a REV2 cortava em 58,50 s, no fim de "depois." pelo Whisper, e perdia
0,8 s da cauda da palavra e da música). O último corte (Veneza) fica 0,8 s mais longo.

REV2 (Diego, 21/12/2026: "tire o keen e tire qualquer outro efeito audiovisual... só quero áudio nesse vídeo"):
o único som é o áudio original (gravação da tela a partir de 1,40 s), sem keen nem outro efeito. Texto igual ao da
REV1, sobre a imagem nova (`scripts/reel_rev4.py`).

Saídas:
- `rev4/reel_divida_rev4.mp4`: HEVC HLG com o áudio original.
- `rev4/reel_divida_rev4_previa.mp4`: H.264 SDR 720p, mesmo áudio, para ver no celular.

--- texto da REV1 ---

Modelo do Reel de referência (@rlckjoe): título-gancho no alto enquanto a primeira frase é dita (0–9,68 s), sem
legenda; depois a legenda no meio da tela, que vai aparecendo palavra por palavra no tempo da fala.

Fonte e estilo da série "0 euros" (pedido do Diego, 21/12/2026: "mude a fonte pra do reels de 0 euros";
padrão de 14/12/2026 em `reels/paris-gratis/scripts/texto_rev4.py`):
- Montserrat (variável, Google Fonts, OFL, em `fontes_texto/`), branco com contorno preto, sem sombra nem caixa;
- gancho: ExtraBold 84 px, caixa alta, entrelinha apertada, topo em y 290;
- legenda: ExtraBold 62 px, contorno 5 px; a palavra que está sendo dita fica em Amarelo Chegada #FFC21A
  (padrão de edição de 19/11/2026, CLAUDE.md 12: o grupo branco e cada palavra colorida quando é dita);
- tudo centrado em x 540 (W / 2), linhas de até 808 px, dentro de x 72–944 e y 256–1440;
- branco do texto a 100% do sinal HLG (`NIVEL`, REV3 de Paris).

Tempos: alinhamento palavra a palavra do faster-whisper large-v3 sobre o áudio gravado da tela
(`rev1/transcricao_audio.json`, tempo do áudio = tempo da gravação − 1,40 s). Transcrição automática: a
conferência auditiva é do Diego. Texto da legenda = o que é falado ("tô", como na legenda do autor do áudio).

Saídas:
- `rev1/reel_divida_rev1.mp4`: HEVC HLG, áudio só com o `keen` no fim do gancho. Para postar com "Usar áudio".
- `rev1/reel_divida_rev1_previa.mp4`: H.264 SDR, com o áudio de referência + keen, só para conferir a sincronia.

Rodar de dentro de reels/divida-mais-cara/:
    python3 scripts/texto_rev4.py
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
W, H = 1080, 1920
REV = "rev4"
BASE = "_tmp/rev4/reel_divida_rev4_sem_texto.mp4"
DURACAO = 59.30  # REV3: fim real do áudio
OFFSET = 1.40  # início do áudio na gravação da tela
REF = "fonte/ScreenRecording_referencia.mp4"
FIM_GANCHO = 9.68  # "Não" (primeira palavra legendada): corte do gancho
NIVEL = 1.0
FONTE = "fontes_texto/Montserrat[wght].ttf"
COR = ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
X265 = ["-c:v", "libx265", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p10le", "-profile:v", "main10", "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error"] + COR

BRANCO = (255, 255, 255)
AMARELO = (0xFF, 0xC2, 0x1A)  # Amarelo Chegada, tokens V2 color.signal.500 (cor de destaque da série "0 euros")
PRETO = (0, 0, 0)
CX = W // 2
LARG_MAX = 808
GANCHO = ("ExtraBold", 84, 7)
LEGENDA = ("ExtraBold", 62, 5)
CENTRO_LEGENDA = 1250  # layout.reel.zone-caption-y (tokens V2)

GANCHO_TXT = "A DÍVIDA\nMAIS CARA\nDO MUNDO"
GANCHO_TOPO = 290

# grupos da legenda, na ordem da fala; cada grupo some quando o próximo começa
GRUPOS = [
    "Não tô falando de cartão de crédito,",
    "financiamento, empréstimo.",
    "Eu tô falando de deixar",
    "a tua vida para depois.",
    "Ah, quando sobrar um dinheiro eu viajo,",
    "quando o negócio melhorar eu descanso,",
    "quando a vida tiver",
    "organizada eu aproveito.",
    "Meu parceiro,",
    "quantas vezes você já falou isso?",
    "Mas pô, Rick, primeiro eu tenho que",
    "construir meu patrimônio.",
    "Claro que tem,",
    "eu também tô construindo o meu.",
    "Só que tem uma armadilha nisso tudo.",
    "Você acredita que um dia vai acordar",
    "sem problemas, sem contas,",
    "sem preocupações?",
    "E sabe quando esse dia vai chegar,",
    "meu parceiro?",
    "Nunca!",
    "Sempre vai ter alguma coisa para resolver.",
    "Então, meu parceiro, construa patrimônio,",
    "ganhe dinheiro, cresça,",
    "mas aproveita o caminho.",
    "Porque o tempo é a única dívida",
    "que você não consegue pagar depois.",
]
# o que a transcrição ouviu × o que a legenda escreve (fala coloquial, como na legenda do autor)
TROCAS = {"estou": "tô", "estiver": "tiver"}

_fontes = {}


def fonte(peso, tam):
    if (peso, tam) not in _fontes:
        f = ImageFont.truetype(FONTE, tam)
        f.set_variation_by_name(peso)
        _fontes[(peso, tam)] = f
    return _fontes[(peso, tam)]


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def tempos_das_palavras():
    with open("rev1/transcricao_audio.json") as f:
        segs = json.load(f)
    ouvidas = [(w["w"].strip(), w["s"] - OFFSET, w["e"] - OFFSET) for s in segs for w in s["words"]]
    i = next(k for k, (p, s, _) in enumerate(ouvidas) if norm(p) == "nao" and abs(s - FIM_GANCHO) < 0.05)
    grupos = []
    for g in GRUPOS:
        palavras = []
        for p in g.split():
            ouv, s, e = ouvidas[i]
            if norm(TROCAS.get(norm(ouv), ouv)) != norm(p):
                sys.exit(f"alinhamento: legenda {p!r} × ouvido {ouv!r} em {s:.2f} s")
            palavras.append((p, s, e))
            i += 1
        grupos.append(palavras)
    return grupos


def layout(palavras, f, cont):
    """Quebra o grupo em até 2 linhas de ≤ 808 px e devolve (x, y_base) de cada palavra, centrando cada linha."""
    esp = f.getlength(" ")
    linhas, atual = [], []
    for n, (p, *_r) in enumerate(palavras):
        teste = " ".join(palavras[k][0] for k in atual + [n])
        if atual and f.getlength(teste) + 2 * cont > LARG_MAX:
            linhas.append(atual)
            atual = []
        atual.append(n)
    linhas.append(atual)
    if len(linhas) > 2:
        sys.exit(f"grupo com mais de 2 linhas: {' '.join(p for p, *_ in palavras)}")
    passo = round(f.size * 1.12)
    topo = CENTRO_LEGENDA - (passo * len(linhas)) // 2
    pos = {}
    for li, idx in enumerate(linhas):
        larg = f.getlength(" ".join(palavras[k][0] for k in idx))
        x = CX - larg / 2
        yb = topo + li * passo + round(passo * 0.80)
        for k in idx:
            pos[k] = (x, yb)
            x += f.getlength(palavras[k][0]) + esp
    return pos


def desenhar(itens):
    """itens: (texto, fonte, cor, contorno, x, y_base, âncora) → RGBA 1080 × 1920 e caixas."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    caixas = []
    for txt, f, cor, cont, x, yb, anc in itens:
        d.text((x, yb), txt, font=f, fill=cor + (255,), anchor=anc, stroke_width=cont, stroke_fill=PRETO + (255,))
        caixas.append(d.textbbox((x, yb), txt, font=f, anchor=anc, stroke_width=cont))
    for x0, y0, x1, y1 in caixas:
        if x0 < 72 or x1 > 944 or y0 < 256 or y1 > 1440:
            sys.exit(f"fora da zona segura: {(x0, y0, x1, y1)}")
    return img, caixas


def srgb_para_hlg_yuv(rgba):
    a = rgba[..., 3].astype(np.float32) / 255
    c = rgba[..., :3].astype(np.float32) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
    disp = (lin @ m.T).clip(0) * NIVEL
    yd = disp @ np.array([0.2627, 0.6780, 0.0593], np.float32)
    cena = disp * np.where(yd > 0, yd, 1)[..., None] ** ((1 - 1.2) / 1.2)
    ca, cb, cc = 0.17883277, 0.28466892, 0.55991073
    e = np.where(cena <= 1 / 12, np.sqrt(3 * cena), ca * np.log(np.maximum(12 * cena - cb, 1e-6)) + cc)
    yy = e @ np.array([0.2627, 0.6780, 0.0593], np.float32)
    u = (e[..., 2] - yy) / 1.8814
    v = (e[..., 0] - yy) / 1.4746
    return 64 + 876 * yy, 512 + 896 * u, 512 + 896 * v, a


def preparar(rgba):
    arr = np.asarray(rgba)
    ys, xs = np.nonzero(arr[..., 3])
    y0, y1 = ys.min() // 2 * 2, (ys.max() // 2 + 1) * 2
    x0, x1 = xs.min() // 2 * 2, (xs.max() // 2 + 1) * 2
    yy, u, v, a = srgb_para_hlg_yuv(arr[y0:y1, x0:x1])
    a2 = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean(axis=(1, 3))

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


def estados():
    """Lista de (quadro_inicial, quadro_final, RGBA, descrição): um estado por palavra dita."""
    out = []
    fg = fonte(*GANCHO[:2])
    linhas = GANCHO_TXT.split("\n")
    passo = round(GANCHO[1] * 0.98)
    itens = [(l, fg, BRANCO, GANCHO[2], CX, GANCHO_TOPO + i * passo + round(passo * 0.80), "ms") for i, l in enumerate(linhas)]
    img, cx = desenhar(itens)
    out.append((0, round(FIM_GANCHO * FPS), img, "gancho", cx))
    fl = fonte(*LEGENDA[:2])
    grupos = tempos_das_palavras()
    for gi, g in enumerate(grupos):
        pos = layout(g, fl, LEGENDA[2])
        fim_grupo = grupos[gi + 1][0][1] if gi + 1 < len(grupos) else DURACAO
        fim_grupo = min(fim_grupo, g[-1][2] + 0.8)  # numa pausa longa a legenda sai 0,8 s depois da última palavra
        for k, (p, s, e) in enumerate(g):
            ate = g[k + 1][1] if k + 1 < len(g) else fim_grupo
            itens = [(g[j][0], fl, AMARELO if j == k else BRANCO, LEGENDA[2], *pos[j], "ls") for j in range(k + 1)]
            img, cx = desenhar(itens)
            out.append((round(s * FPS), round(ate * FPS), img, " ".join(x[0] for x in g[: k + 1]), cx))
    return out


def main():
    os.makedirs(f"{REV}/qa_frames", exist_ok=True)
    est = estados()
    camadas = [(a, b, preparar(img)) for a, b, img, *_ in est]
    registro = [{"de": round(a / FPS, 3), "ate": round(b / FPS, 3), "texto": t, "caixas": c} for a, b, _, t, c in est]
    n = round(DURACAO * FPS)

    # áudio: só o original (sem keen nem outro efeito)
    os.makedirs("_tmp/rev4", exist_ok=True)
    pista = "_tmp/rev4/audio_original.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{OFFSET}", "-t", f"{DURACAO}", "-i", REF, "-vn",
                    "-af", "aresample=48000,aformat=channel_layouts=stereo", pista], check=True)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"],
                           stdout=subprocess.PIPE)
    final = f"{REV}/reel_divida_{REV}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", f"{W}x{H}",
                            "-r", str(FPS), *COR, "-i", "-", "-i", pista, "-map", "0:v", "-map", "1:a", *X265,
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{DURACAO:.3f}", "-movflags", "+faststart", final],
                           stdin=subprocess.PIPE)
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

    previa = f"{REV}/reel_divida_{REV}_previa.mp4"
    tm = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=720:1280"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-filter_complex", f"[0:v]{tm}[v]",
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-c:a", "aac", "-b:a", "128k",
                    "-t", f"{DURACAO}", "-movflags", "+faststart", previa], check=True)
    with open(f"{REV}/textos.json", "w") as f:
        json.dump({"fonte": "Montserrat (variável, Google Fonts, OFL)", "cor_destaque": "#FFC21A",
                   "audio": "só o original (gravação da tela a partir de 1,40 s), sem keen", "estados": registro}, f, ensure_ascii=False, indent=1)
    print(f"{final}: {n} quadros, {len(est)} estados de texto · {previa}")


if __name__ == "__main__":
    main()
