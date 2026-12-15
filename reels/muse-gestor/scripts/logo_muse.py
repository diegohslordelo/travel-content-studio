"""Recorta o ícone e o nome do Muse da imagem oficial da página da Meta (https://ai.meta.com/muse/, og:image) em PNG
transparente: public/img/muse_logo.png (ícone + nome). Uso: python3 scripts/logo_muse.py (precisa de _tmp/web/v1.png)."""
from PIL import Image
import numpy as np
a = np.asarray(Image.open("_tmp/web/v1.png").convert("RGB")).astype(float)
x0, y0, S, ss, n, k = 969, 298, 460, 4, 5.0, 1.018   # k > 1: máscara 0,9% para dentro (tira a borda azulada da sombra)
g = ((np.arange(S * ss) + 0.5) / (S * ss) * 2 - 1) * k
X, Y = np.meshgrid(g, g)
m = ((np.abs(X) ** n + np.abs(Y) ** n) <= 1).reshape(S, ss, S, ss).mean(axis=(1, 3))
icon = np.dstack([a[y0:y0 + S, x0:x0 + S], m * 255]).astype(np.uint8)
wx0, wy0, wx1, wy1 = 975, 874, 1432, 1017
w = a[wy0:wy1, wx0:wx1]
bg = np.median(np.concatenate([a[wy0 - 6:wy0, wx0:wx1].reshape(-1, 3), a[wy1:wy1 + 6, wx0:wx1].reshape(-1, 3)]), axis=0)
ink = np.array([11, 20, 26.0]); L = np.array([0.299, 0.587, 0.114])
al = np.clip((bg @ L - w @ L) / (bg @ L - ink @ L), 0, 1)
word = np.dstack([np.broadcast_to(ink, w.shape), al * 255]).astype(np.uint8)
W = 520; H = S + 70 + word.shape[0]
out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
out.alpha_composite(Image.fromarray(icon, "RGBA"), ((W - S) // 2, 0))
out.alpha_composite(Image.fromarray(word, "RGBA"), ((W - word.shape[1]) // 2, S + 70))
out.save("public/img/muse_logo.png")
print("public/img/muse_logo.png", out.size)
