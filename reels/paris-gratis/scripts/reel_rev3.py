"""Reel "Tudo que fizemos de graça em Paris em um dia" · REV3.

Muda em relação à REV2 (pedido do Diego, 03/12/2026: "Você não colocou a pirâmide centralizada. Nossa viagem começou no
Campo de Marte. Altere isso"):
1. Campo de Marte entra como primeiro ponto, logo depois do gancho e antes do Trocadéro: torre inteira no
   centro, plano aberto (IMG_2762, 11:48; o IMG_2765 cortava o topo da torre no recorte 9:16). O gancho (selfie no Campo de Marte) não muda.
2. Pirâmide do Louvre: o IMG_3023 (a Marina andando entre as pirâmides pequenas, a grande no canto) sai e entra o IMG_3019
   (14:24), o Diego andando até a pirâmide grande. A câmera vira devagar para a direita (topo da pirâmide medido no bruto de
   x 0,483 a 0,569 do quadro horizontal em 2,5 s), então o recorte 9:16 acompanha o topo: a pirâmide fica no centro do
   começo ao fim. A ponta da pirâmide está quase na borda de cima do bruto: neste corte o recorte fica encostado no topo
   (a estabilização só corrige na horizontal; tremor de 0,9 px/quadro) para não cortar a ponta.

O resto é a REV2 (../scripts/reel_rev2.py): mesmos cortes e tempos, CTA com a placa do DS composta em HLG, só o clack.

Rodar de dentro de reels/paris-gratis/ (a placa é a mesma da REV2: copie _tmp/rev2/cta.mov para _tmp/rev3/ ou renderize
a composição CtaPlacaParis como no cabeçalho do reel_rev2.py):
    python3 scripts/reel_rev3.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import reel as r1  # noqa: E402
import reel_rev2 as r2  # noqa: E402

TMP = "_tmp/rev3"
r1.TMP = r2.TMP = TMP
r2.REV = "rev3"
r2.CTA_MOV = f"{TMP}/cta.mov"

_ler = r1.ler_quadros


def ler_quadros(src, t0, nq, fx, girar):
    """Como o da REV1; com fx = (x inicial, x final), o recorte 9:16 anda em linha reta entre os dois no corte."""
    if not isinstance(fx, tuple):
        return _ler(src, t0, nq, fx, girar)
    import subprocess
    import numpy as np
    w, h = r1.dims(src, girar)
    cw = round(h * r1.W / r1.H); cw -= cw % 2
    dur = nq / r1.FPS
    xe = f"2*trunc(min(max(0\\,({fx[0]}+({fx[1]}-{fx[0]})*t/{dur:.4f})*{w}-{cw}/2)\\,{w - cw})/2)"
    vf = f"crop={cw}:{h}:'{xe}':0,scale={r1.WM}:{r1.HM}:flags=lanczos,fps={r1.FPS},format=yuv420p10le"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-an", "-frames:v", str(nq), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-"], capture_output=True).stdout
    WM, HM = r1.WM, r1.HM
    tam = WM * HM * 3 // 2
    if len(raw) // (tam * 2) < nq:
        sys.exit(f"{src}: saíram poucos quadros")
    a = np.frombuffer(raw, dtype="<u2")[: nq * tam].reshape(nq, tam)
    return (a[:, : WM * HM].reshape(nq, HM, WM), a[:, WM * HM: WM * HM * 5 // 4].reshape(nq, HM // 2, WM // 2),
            a[:, WM * HM * 5 // 4:].reshape(nq, HM // 2, WM // 2))


r1.ler_quadros = ler_quadros

_estab, _corte = r1.estabilizar, r1.corte
TOPO = {"louvre"}  # cortes em que o recorte fica encostado no topo do quadro


def corte(nome, *args):
    if nome not in TOPO:
        return _corte(nome, *args)

    def estab_topo(y):
        corr, tremor = _estab(y)
        corr[:, 1] = (r1.HM - r1.H) // 2  # oy = 0
        return corr, tremor
    r1.estabilizar = estab_topo
    try:
        return _corte(nome, *args)
    finally:
        r1.estabilizar = _estab


r1.corte = corte

MARTE = ("marte", "IMG_2762.MOV", 1.50, 75, (0.51, 0.49), False, "Campo de Marte | 0 euros")
LOUVRE = ("louvre", "IMG_3019.MOV", 4.60, 75, (0.483, 0.569), False, "Pirâmide do Louvre (por fora) | 0 euros")
cortes = []
for c in r2.CORTES:
    if c[0] == "trocadero":
        cortes.append(MARTE)
    cortes.append(LOUVRE if c[0] == "louvre" else c)
r2.CORTES = cortes

if __name__ == "__main__":
    r2.main()
