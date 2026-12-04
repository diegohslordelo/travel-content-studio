"""Aperto da voz (REV4, pedido do Diego em 04/12/2026: "diminuir alguns milissegundos entre falas minhas, mas sem cortar
nenhuma palavra … como se não estivesse nem respirando falando").
Cada trecho de edicao.json é aparado pela energia da voz, e não pelo alinhamento: o fim do alinhamento (CTC) costuma cair
75 a 117 ms antes do fim real da palavra, então ele só diz onde procurar.
  1. Envoltória de energia (janela de 10 ms, passo de 5 ms) do áudio já filtrado (o mesmo de preparar.py). Piso = percentil 5
     da gravação inteira (o tom do quarto); silêncio = energia ≤ piso + limiar_db.
  2. Fim: o primeiro silêncio de pelo menos borda_min_s que começa depois do fim alinhado da última palavra (− 0,05 s);
     o corte fica margem_fim_s depois do começo desse silêncio. Início: o último silêncio de borda_min_s que termina antes
     do começo alinhado da primeira palavra (+ 0,05 s); o corte fica margem_inicio_s antes do fim dele.
  3. Pausas internas (respiração entre palavras): silêncio de pelo menos pausa_min_s que não toca o miolo de nenhuma
     palavra alinhada (o terço central), cortado com as mesmas margens.
  4. Só aperta: o novo corte nunca fica fora do trecho de edicao.json, que é o que o Diego já ouviu e aprovou. Onde não
     acha silêncio, o corte de antes fica.
Parâmetros em edicao.json → audio.aperto."""
import numpy as np

SR = 48000
H, W = int(0.005 * SR), int(0.010 * SR)


def envoltoria(x):
    fr = np.lib.stride_tricks.sliding_window_view(x, W)[::H]
    return 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-14)


def silencios(sil, minimo_s):
    """Trechos contínuos de silêncio com pelo menos minimo_s, em segundos (borda = centro do primeiro e do último passo)."""
    out, k, n = [], 0, len(sil)
    while k < n:
        if not sil[k]:
            k += 1
            continue
        j = k
        while j < n and sil[j]:
            j += 1
        t0, t1 = k * H / SR + H / 2 / SR, (j - 1) * H / SR + (W - H / 2) / SR
        if t1 - t0 >= minimo_s:
            out.append((t0, t1))
        k = j
    return out


def apertar(x, trecho, palavras, P):
    """x: gravação inteira (48 kHz, filtrada); trecho: (a, b) em s; palavras: [{ini, fim}] no tempo da gravação.
    Devolve (pedaços [(a, b)], info)."""
    a, b = trecho
    en = envoltoria(x)
    piso = float(np.percentile(en, 5))
    sil = en <= piso + P["limiar_db"]
    pw = [w for w in palavras if w["ini"] >= a - 0.05 and w["fim"] <= b + 0.05]
    info = {"piso_db": round(piso, 1), "inicio": "mantido", "fim": "mantido", "pausas": []}
    if not pw:
        return [(a, b)], info
    w0, w1 = pw[0]["ini"], pw[-1]["fim"]
    R = silencios(sil, P["borda_min_s"])
    nb, na = b, a
    fim = [r for r in R if w1 - 0.05 <= r[0] <= b + P["busca_s"]]
    if fim:
        nb = min(b, fim[0][0] + P["margem_fim_s"], fim[0][1])
        info["fim"] = "apertado" if nb < b else "mantido"
    ini = [r for r in R if a - P["busca_s"] <= r[1] <= w0 + 0.05]
    if ini:
        na = max(a, ini[-1][1] - P["margem_inicio_s"], ini[-1][0])
        info["inicio"] = "apertado" if na > a else "mantido"
    miolos = [(w["ini"] + (w["fim"] - w["ini"]) / 3, w["fim"] - (w["fim"] - w["ini"]) / 3) for w in pw]
    pausas = [r for r in silencios(sil, P["pausa_min_s"])
              if r[0] > na + 0.05 and r[1] < nb - 0.05 and r[0] > w0 and r[1] < w1
              and not any(r[0] < m1 and r[1] > m0 for m0, m1 in miolos)]
    pedacos, cur = [], na
    for r0, r1 in pausas:
        pedacos.append((cur, r0 + P["margem_fim_s"]))
        cur = r1 - P["margem_inicio_s"]
        info["pausas"].append([round(r0, 3), round(r1, 3)])
    pedacos.append((cur, nb))
    return pedacos, info
