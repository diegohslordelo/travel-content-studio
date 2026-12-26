"""Reel "O que você vive" · REV2 · imagem (sem texto).

REV2 (Diego, 26/12/2026): saem os dois planos fechados no rosto dele (café em Amsterdam e Arco do Triunfo) e entram 2 takes
de Itacaré e 2 de Mucugê, enviados por ele. Para caber, saem também o músico de rua e as nuvens. O resto é a REV1.
Três dos vídeos novos são SDR 720p: passam por conversão técnica para HLG sem ajuste
criativo. Branco SDR a 600 nits: é o valor em que a prévia SDR volta ao brilho do arquivo original (a 203 nits ficava
35% mais escura que os outros planos).

--- texto da REV1 ---

Pedido do Diego (26/12/2026): Reel com o áudio de https://www.instagram.com/reel/Dg3l9YFNsaH/ (@soniamarsantos), no
modelo desse Reel (sem título; frase curta no centro da tela, trocando com a fala) e com a pegada de cortes do
"A dívida mais cara do mundo": cortes secos ancorados nas palavras, só acervo dele e da Marina, sem efeito.
Nenhum plano se repete do Reel anterior. Marina andando × Diego andando: 2 × 2.

Reaproveita recorte, estabilização e codificação (HLG 10 bits, sem tratamento de cor) de
`../divida-mais-cara/scripts/reel_rev1.py`.

Rodar de dentro de reels/o-que-voce-vive/:  python3 scripts/reel_rev2.py
"""
import importlib.util
import json
import os
from concurrent.futures import ProcessPoolExecutor

spec = importlib.util.spec_from_file_location("base", "../divida-mais-cara/scripts/reel_rev1.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

FPS = base.FPS
base.TMP = "_tmp/rev2"
SAIDA = "_tmp/rev2/sem_texto.mp4"
DURACAO = 995 / FPS  # fim do áudio original (33,18 s)

# (id, arquivo, entrada no bruto (s), início no Reel (s), foco x (0–1), o que é · palavra do corte)
CORTES = [
    ("aceno",     "IMG_2654.MOV",  1.02,  0.00, 0.52, "Bruges, os dois acenando para a câmera, sem fala · gancho"),
    ("veneza",    "IMG_6016.MOV",  6.00,  1.70, 0.50, "Veneza, sol no Grande Canal · 'que a única coisa'"),
    ("beijo",     "IMG_0617.MOV",  2.45,  4.34, 0.50, "Barcelona, Marina vindo e mandando beijo · 'é o que você vive'"),
    ("ponte",     "IMG_1722.MOV",  8.00,  6.08, 0.42, "Amsterdam, Diego andando na ponte do Vondelpark · 'você vai começar a viver'"),
    ("mucuge_rio", "hlg_mucuge_rio.mov", 6.00, 8.22, 0.50, "Mucugê, rio de água escura, panorâmica · 'Tem muita coisa que a gente não percebe'"),
    ("sol_roma",  "IMG_5205.MOV",  4.50, 10.46, 0.50, "Roma, sol sobre a Piazza del Popolo · 'olha o quão massa é'"),
    ("malas",     "IMG_2094.MOV",  0.60, 12.40, 0.50, "Amsterdam, Marina andando com as malas · 'sair de casa'"),
    ("itacare_mar", "hlg_itacare_mar.mov", 1.60, 13.90, 0.50, "Itacaré, mar visto do costão · 'voltar pra casa bem'"),
    ("selfie",    "IMG_0909.MOV", 11.50, 16.42, 0.51, "Barcelona, selfie dos dois, sem fala · 'com as pessoas que você gosta'"),
    ("mucuge_salto", "mucuge_salto.mov", 1.20, 18.56, 0.50, "Mucugê, salto da pedra no rio · 'só felicidade'"),
    ("itacare_prancha", "hlg_itacare_prancha.mov", 7.90, 20.36, 0.50, "Itacaré, na água com a prancha · 'não é só felicidade'"),
    ("chuva",     "IMG_1543.MOV",  1.80, 21.90, 0.72, "Amsterdam, Marina de guarda-chuva · 'um monte de coisa ruim'"),
    ("trilha",    "IMG_2681.MOV",  4.00, 24.44, 0.47, "Bruges, Diego andando no parque · 'aprender a lidar'"),
    ("beco",      "IMG_0955.MOV",  0.40, 26.72, 0.50, "Barcelona, Marina andando no Bairro Gótico · 'Mas e aí?'"),
    ("canal",     "IMG_2067.MOV",  1.00, 29.64, 0.50, "Amsterdam, canal com céu rosa · 'ou como aprendizado?'"),
]


SDR = ["itacare_mar", "itacare_prancha", "mucuge_rio"]
SDR_HLG = ("zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=linear:npl=600,format=gbrpf32le,"
           "zscale=p=bt2020:t=arib-std-b67:m=bt2020nc:r=tv:npl=600,format=yuv420p10le")


def converter(n):
    if not os.path.exists(f"fonte/hlg_{n}.mov"):
        base.sh(["ffmpeg", "-v", "error", "-y", "-i", f"fonte/{n}.mp4", "-an", "-vf", SDR_HLG, *base.X265, "-crf", "12",
                 f"fonte/hlg_{n}.mov"])


def um(a):
    return base.corte(*a)


def main():
    os.makedirs("rev2", exist_ok=True)
    os.makedirs(base.TMP, exist_ok=True)
    ini = [round(c[3] * FPS) for c in CORTES] + [round(DURACAO * FPS)]
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(converter, SDR))
        med = list(ex.map(um, [(c[0], c[1], c[2], ini[n + 1] - ini[n], c[4], 1.0) for n, c in enumerate(CORTES)]))
    with open(f"{base.TMP}/lista.txt", "w") as f:
        f.writelines(f"file '{c[0]}.mp4'\n" for c in CORTES)
    base.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{base.TMP}/lista.txt", "-c:v", "copy",
             "-tag:v", "hvc1", SAIDA])
    tempos = [{"id": c[0], "fonte": c[1], "entrada_s": c[2], "de": round(ini[n] / FPS, 3), "ate": round(ini[n + 1] / FPS, 3),
               "descricao": c[5], **med[n]} for n, c in enumerate(CORTES)]
    with open("rev2/tempos.json", "w") as f:
        json.dump({"fps": FPS, "duracao_s": round(DURACAO, 3), "cortes": tempos}, f, ensure_ascii=False, indent=1)
    print(SAIDA, round(DURACAO, 2))


if __name__ == "__main__":
    main()
