"""Alinhamento forçado palavra a palavra (torchaudio MMS_FA) sobre o texto conferido de cada trecho (edicao.json).
É o tempo de cada palavra da legenda que acende com a voz. Números e nomes estrangeiros são alinhados por uma grafia
de pronúncia (só para o alinhamento; a legenda mostra a grafia de edicao.json).
Roda de dentro de reels/amsterdam-nao-te-quer/rev1:  python3 scripts/alinhar.py
Saída: transcricao_alinhada.json (tempos no arquivo bruto)"""
import json, os, re, subprocess, unicodedata
import numpy as np, torch, torchaudio

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ed = json.load(open(os.path.join(AQUI, "edicao.json"), encoding="utf-8"))
FONTE = os.path.join(AQUI, ed["fonte_dir"])
PRONUNCIA = {"24": "vinte e quatro", "2025": "dois mil e vinte e cinco", "10": "dez", "6": "seis", "11": "onze", "3": "tres",
             "anne": "ani", "frank": "frenk", "pijp": "paip", "cuyp": "cuip", "stroopwafel": "istrupuafou", "sarphatipark": "safatipark",
             "jordaan": "iordan", "fabel": "feibou", "friet": "frait", "online": "onlaine"}

bundle = torchaudio.pipelines.MMS_FA
modelo = bundle.get_model(with_star=False)
alinhar = bundle.get_aligner()
tok = bundle.get_tokenizer()


def roman(w):
    k = re.sub(r"[^\wÀ-ÿ]", "", w.lower())
    w = PRONUNCIA.get(k, k)
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c))
    return [re.sub(r"[^a-z']", "", p) for p in w.split() if re.sub(r"[^a-z']", "", p)]


r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(FONTE, ed["fontes"]["Q"]), "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                    "-f", "f32le", "-"], capture_output=True, check=True)
a = np.frombuffer(r.stdout, dtype=np.float32)
saida = {}
for f in ed["falas"]:
    i0, i1 = int(f["in"] * 16000), int(f["out"] * 16000)
    wav = torch.from_numpy(a[i0:i1].copy()).unsqueeze(0)
    palavras = f["texto"].split()
    partes = [roman(w) for w in palavras]  # uma palavra escrita pode virar várias faladas ("10h15" = "dez e quinze")
    planas = [p for ps in partes for p in ps]
    with torch.inference_mode():
        em, _ = modelo(wav)
        spans = alinhar(em[0], tok(planas))
    razao = wav.shape[1] / em.shape[1] / 16000
    lista, k = [], 0
    for w, ps in zip(palavras, partes):
        sp = [s for x in spans[k:k + len(ps)] for s in x]
        k += len(ps)
        ini = f["in"] + sp[0].start * razao
        fim = f["in"] + sp[-1].end * razao
        lista.append({"texto": w, "ini": round(ini, 3), "fim": round(fim, 3), "prob": round(float(np.mean([s.score for s in sp])), 3)})
    saida[f["id"]] = lista
    print(f["id"], " ".join(f"{x['texto']}[{x['ini']:.2f}-{x['fim']:.2f}|{x['prob']:.2f}]" for x in lista))
json.dump(saida, open(os.path.join(AQUI, "transcricao_alinhada.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
