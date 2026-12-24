"""Tremor de cada proxy (_tmp/px/*.mp4, 540x960, 30 qps): fluxo óptico + modelo afim parcial entre quadros; tremor = resíduo da
trajetória menos a gaussiana (sigma 12 quadros), em px da tela 1080, e movimento = velocidade da câmera (px/s, tela 1080). Por segundo."""
import sys, glob, json, os
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
def mede(f):
    c = cv2.VideoCapture(f); pr = None; tj = [np.zeros(3)]
    while True:
        ok, fr = c.read()
        if not ok: break
        g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (270, 480), interpolation=cv2.INTER_AREA)
        if pr is not None:
            d = np.zeros(3); p0 = cv2.goodFeaturesToTrack(pr, 200, 0.01, 8)
            if p0 is not None:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(pr, g, p0, None); k = st.ravel() == 1
                if k.sum() > 10:
                    M, _ = cv2.estimateAffinePartial2D(p0[k], p1[k])
                    if M is not None: d = np.array([M[0,2]+(M[0,0]-1)*135+M[0,1]*240, M[1,2]+M[1,0]*135+(M[1,1]-1)*240, np.arctan2(M[1,0], M[0,0])])
            tj.append(tj[-1] + d)
        pr = g
    t = np.array(tj); s = 12; r = 36; ker = np.exp(-0.5*(np.arange(-r, r+1)/s)**2); ker /= ker.sum()
    if len(t) < 40: return f, None
    su = np.stack([np.convolve(np.pad(t[:, i], r, mode="reflect", reflect_type="odd"), ker, "valid") for i in range(3)], 1)
    j = np.hypot(*(t - su)[:, :2].T) * 4; v = np.hypot(*np.gradient(su[:, :2], axis=0).T) * 4 * 30
    return f, [[round(float(np.sqrt(np.mean(j[a:a+30]**2))), 1), round(float(v[a:a+30].mean()))] for a in range(0, len(t), 30)]
if __name__ == "__main__":
    fs = [f"_tmp/px/{n}.mp4" for n in sys.argv[1:]] or sorted(glob.glob("_tmp/px/*.mp4"))
    with ProcessPoolExecutor(4) as ex:
        for f, r in ex.map(mede, fs): print(os.path.basename(f)[:4], " ".join(f"{i}:{a}/{b}" for i, (a, b) in enumerate(r or [])), flush=True)
