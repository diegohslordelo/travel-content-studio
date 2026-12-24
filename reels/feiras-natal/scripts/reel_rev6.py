"""Reel "Feiras de Natal na Europa" · REV6: a REV5 com gancho novo e a lista no meio da tela (centro em y 960), um pouco maior.
Rodar de dentro de reels/feiras-natal/: python3 scripts/reel_rev6.py [cenas a refazer, ex.: 0 1]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_rev5 as r5  # noqa: E402

r4 = r5.r4
r2, r3 = r4.r2, r4.r3
GANCHO = ["ACHA QUE ACABOU?", "O NATAL NA EUROPA", "NÃO ACABA DIA 25"]
GANCHO_2 = "Feiras de graça até janeiro"
r4.FINAL = "rev6/reel_feiras-natal_rev6.mp4"


def camadas():
    g, g2, l, a = r2.fonte("ExtraBold", 70), r2.fonte("SemiBold", 48), r2.fonte("ExtraBold", 60), r2.fonte("SemiBold", 44)
    r2.camada([(340 + i * 80, g, 7, [(t, r2.BRANCO)]) for i, t in enumerate(GANCHO)]
              + [(340 + 3 * 80 - 4, g2, 4, [(GANCHO_2, r2.BRANCO)])]).save("_tmp/c0.png")
    r2.camada([(776 + i * 84, l, 6, [(c, r2.BRANCO), (d, r2.AMARELO)]) for i, (c, d) in enumerate(r2.LISTA)]
              + [(776 + 5 * 84 - 8, a, 5, [(r4.AVISO, r2.BRANCO)])]).save("_tmp/c1.png")
    r3.camada().save("_tmp/c2.png")


r4.camadas = camadas

if __name__ == "__main__":
    r4.main()
