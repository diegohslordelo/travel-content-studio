"""Variantes da edição (REV2, pedido do Diego em 04/12/2026: "a original, a acelerada e uma com cortes").
A variante vem da variável de ambiente VARIANTE (padrão: original) e muda só o que o edicao.json e o cenas.json dizem em
"variantes" → <nome>. Cada variante escreve em pastas próprias, para uma não apagar a outra:
  public/<variante>/  voz.wav, sfx.wav, broll/      (o Remotion lê de public/, então os caminhos nas props são relativos a ele)
  _tmp/<variante>/    trechos.json, palavras.json, props*.json, broll/, render e master intermediários
Regras do overlay:
  edicao.json · variantes.<v>.falas.<id> = null (a fala sai) ou {trechos, texto, ...} (substitui esses campos)
               variantes.<v>.alvo_s = duração total desejada: a voz é acelerada por igual, sem mudar o tom
               (rubberband), e as palavras vêm da variante base com o tempo dividido pela velocidade
  cenas.json · variantes.<v>.remover_cenas, .cenas.<id> (campos trocados; "video" é mesclado), .remover_valores (rótulos),
               .placar, .cta, .total, .mapas (campos trocados). As cenas são reordenadas pelo início resolvido."""
import copy, json, os

VAR = os.environ.get("VARIANTE", "original")
TMP = os.path.join("_tmp", VAR)
PUB = os.path.join("public", VAR)


def _ler(n):
    return json.load(open(n, encoding="utf-8"))


def pastas():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(PUB, exist_ok=True)


def edicao():
    d = _ler("edicao.json")
    ov = d.get("variantes", {}).get(VAR, {})
    falas = []
    for fa in d["falas"]:
        if fa["id"] in ov.get("falas", {}):
            o = ov["falas"][fa["id"]]
            if o is None:
                continue
            fa = {**fa, **o}
        falas.append(fa)
    d["falas"] = falas
    d["alvo_s"] = ov.get("alvo_s")
    d["base"] = ov.get("base")
    return d


def cenas():
    c = _ler("cenas.json")
    ov = c.get("variantes", {}).get(VAR, {})
    fora = set(ov.get("remover_cenas", []))
    novas = []
    for s in c["cenas"]:
        if s["id"] in fora:
            continue
        o = ov.get("cenas", {}).get(s["id"])
        if o:
            s = copy.deepcopy(s)
            for k, v in o.items():
                if k == "video":
                    s["video"] = {**s["video"], **v}
                else:
                    s[k] = v
        novas.append(s)
    c["cenas"] = novas
    c["valores"] = [v for v in c["valores"] if v["rotulo"] not in set(ov.get("remover_valores", []))]
    for k in ["placar", "cta", "total"]:
        if k in ov:
            c[k] = {**c[k], **ov[k]}
    if "mapas" in ov:
        for m, v in ov["mapas"].items():
            c["mapas"][m] = {**c["mapas"][m], **v}
    return c
