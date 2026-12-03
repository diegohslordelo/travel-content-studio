"""Decide o texto e os cortes de cada bloco de voz a partir do alinhamento forçado no arquivo BRUTO (não decupado).
1. Variantes {a|b} do texto gravado (onde o Whisper normaliza a fala ou os dois modelos discordam) e variantes de leitura
   (PRONUNCIA): fica a de menor −log p (perda CTC) — a que o áudio sustenta melhor.
2. O fim de cada palavra não entra no silêncio detectado (−38 dB, 0,2 s). Entrada = início da 1ª palavra − 0,08 s; saída = fim da última + 0,15 s (nenhuma palavra perde começo ou fim); pausa
   interna > 0,35 s é cortada (0,12 s depois da palavra, 0,08 s antes da seguinte).
Uso (de dentro de reels/barcelona-custo/): python3 scripts/cortes.py   → reescreve 'texto' e 'trechos' em edicao.json e
grava _tmp/cortes.json (palavras no tempo do bruto, com a probabilidade de cada uma)."""
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alinhamento import PRONUNCIA, alinhar, alvo, chave, emissoes, nll

ANTES, DEPOIS = 0.08, 0.15
PAUSA_MAX = 0.35  # pausa interna maior que isso é cortada (decupagem: sem espaço entre as falas)


def le16(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, dtype=np.float32)


def silencios(f, db=-38, dur=0.2):
    """Intervalos de silêncio do bruto (ffmpeg silencedetect)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", f"silencedetect=n={db}dB:d={dur}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ini = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", r)]
    fim = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", r)]
    out = []
    for a, b in zip(ini, fim + [1e9] * (len(ini) - len(fim))):
        if out and a - out[-1][1] < 0.15:  # estalo curto no meio do silêncio não é fala
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def aparar(al, sil):
    """O CTC estica a 1ª/última palavra para dentro do silêncio vizinho: a palavra termina onde o silêncio começa
    (e começa onde ele acaba)."""
    out = []
    for i0, i1, p in al:
        for s0, s1 in sil:
            if i0 < s0 < i1 and s1 >= i1 - 0.02:
                i1 = s0
            if s0 <= i0 < s1 < i1:
                i0 = s1
        out.append((i0, i1, p))
    return out


def opcoes(texto):
    """'a {x|y} b' → partes [['a'], ['x','y'] , ['b']] em palavras."""
    out = []
    for m in re.finditer(r"\{([^}]*)\}|(\S+)", texto):
        if m.group(1) is not None:
            out.append(("var", [o.strip() for o in m.group(1).split("|")]))
        else:
            out.append(("fixo", m.group(2)))
    return out


def monta(partes, esc):
    ws = []
    for k, (tp, v) in enumerate(partes):
        ws += (v[esc.get(k, 0)].split() if tp == "var" else [v])
    return ws


d = json.load(open("edicao.json", encoding="utf-8"))
saida = {}
for fa in d["falas"]:
    x = le16(f"fonte/voz/{fa['fonte']}.m4a")
    dur = len(x) / 16000
    em = emissoes(x)
    passo = dur / em.shape[1]
    partes = opcoes(fa["texto_gravado"])
    esc, decisoes = {}, []
    for k, (tp, v) in enumerate(partes):  # variantes do texto, uma por vez
        if tp != "var":
            continue
        custos = [nll(em, alvo(monta(partes, {**esc, k: j}))[0]) for j in range(len(v))]
        esc[k] = int(np.argmin(custos))
        decisoes.append(f"{'/'.join(v)} → '{v[esc[k]]}' ({', '.join(f'{c:.1f}' for c in custos)})")
    ws = monta(partes, esc)
    lei = {}
    for i, w in enumerate(ws):  # variantes de leitura (números, siglas)
        vs = PRONUNCIA.get(chave(w), [])
        if len(vs) > 1:
            custos = [nll(em, alvo(ws, {**lei, i: j})[0]) for j in range(len(vs))]
            lei[i] = int(np.argmin(custos))
            decisoes.append(f"leitura de '{w}' → '{vs[lei[i]]}' ({', '.join(f'{c:.1f}' for c in custos)})")
    seq, dono = alvo(ws, lei)
    al = aparar(alinhar(em, seq, dono, len(ws), 0.0, passo), silencios(f"fonte/voz/{fa['fonte']}.m4a"))
    a = max(0.0, al[0][0] - ANTES)
    b = min(dur, al[-1][1] + DEPOIS)
    fa["texto"] = " ".join(ws)
    trechos, ini = [], a
    for (w0, w1, _), (v0, _, _) in zip(al[:-1], al[1:]):
        if v0 - w1 > PAUSA_MAX:
            trechos.append([round(ini, 2), round(w1 + 0.12, 2)])
            ini = v0 - ANTES
    trechos.append([round(ini, 2), round(b, 2)])
    fa["trechos"] = trechos
    fa["leituras"] = {ws[i]: PRONUNCIA[chave(ws[i])][j] for i, j in lei.items()}
    saida[fa["id"]] = {"palavras": [{"t": w, "ini": round(i0, 3), "fim": round(i1, 3), "prob": round(p, 3)} for w, (i0, i1, p) in zip(ws, al)],
                       "decisoes": decisoes, "dur": round(dur, 3)}
    fracas = [f"{w}({p:.2f})" for w, (_, _, p) in zip(ws, al) if p < 0.5]
    print(f"{fa['id']} {fa['fonte']} trechos {fa['trechos']} de {dur:.2f} s · 1ª palavra {al[0][0]:.2f} · última termina {al[-1][1]:.2f}")
    print(f"   {fa['texto']}")
    for x_ in decisoes:
        print("   decisão:", x_)
    if fracas:
        print("   palavras com prob < 0,5:", ", ".join(fracas))
json.dump(d, open("edicao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(saida, open("_tmp/cortes.json", "w"), ensure_ascii=False, indent=1)
