"""Reel "Feiras de Natal na Europa" · REV5: a REV4 com o gancho de 3 s (era 2,5). Lista (6 s) e CTA (3 s) iguais.
Rodar de dentro de reels/feiras-natal/: python3 scripts/reel_rev5.py [cenas a refazer, ex.: 0]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_rev4 as r4  # noqa: E402

r4.CENAS[0] = ("fonte/IMG_5230.MOV", 0.0, 90, *r4.CENAS[0][3:])
r4.FINAL = "rev5/reel_feiras-natal_rev5.mp4"
r4.DURACAO = 12.0

if __name__ == "__main__":
    r4.main()
