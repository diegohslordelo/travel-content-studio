"""Dados dos dois mapas do Reel (cores naturais de mapa, tokens color.map do DS V2; desenho em
design-system/remotion/src/bcn/ReelBarcelona.tsx):
  1. Espanha (deslocamento de trem Madrid → Barcelona): países do Natural Earth 1:50m (domínio público).
  2. Barcelona (bairro Gràcia, hotel e pontos turísticos): ruas, parques e água do OpenStreetMap (© colaboradores do
     OpenStreetMap, ODbL; consulta Overpass em dados/overpass_bcn.txt).
Coordenadas em px do cartão (872 × 840), geometria simplificada a 0,5 px. Saída: dados/mapa_espanha.json, dados/mapa_bcn.json.
Uso (de dentro de reels/barcelona-custo/): python3 scripts/mapas.py
Entradas (fora do git): _tmp/osm_bcn.json (resposta da consulta Overpass), _tmp/osm_ruas/tile_*.osm (ruas residenciais em
volta do hotel: 9 recortes da API do OSM, /api/0.6/map, lon 2.134–2.167 × lat 41.390–41.4125, baixados em 03/12/2026 porque
os espelhos do Overpass falharam) e _tmp/ne_50m_admin_0_countries.geojson
(https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson)."""
import json, math
from shapely.geometry import LineString, MultiPolygon, Polygon, box, shape
from shapely.ops import polygonize, unary_union

W, H = 872, 840
TOL = 0.5

# lugares (lat, lon): conferidos no OpenStreetMap
LUGARES = {
    "hotel": (41.4021877, 2.1510475),    # Aparthotel Silver, Carrer de Bretón de los Herreros 26 (Vila de Gràcia)
    "sagrada": (41.40363, 2.17436),      # Basílica de la Sagrada Família
    "guell": (41.41449, 2.15270),        # Park Güell (Plaça de la Natura)
    "campnou": (41.38088, 2.12282),      # Spotify Camp Nou
    "centro": (41.38706, 2.17005),       # Plaça de Catalunya
}
CIDADES = {"madrid": (40.4168, -3.7038), "barcelona": (41.3851, 2.1734)}
# linha de alta velocidade Madrid–Barcelona pelas estações (Atocha, Guadalajara-Yebes, Calatayud, Zaragoza-Delicias,
# Lleida Pirineus, Camp de Tarragona, Barcelona Sants)
ROTA = [(40.4066, -3.6892), (40.5927, -3.1225), (41.3523, -1.6372), (41.6581, -0.9109), (41.6200, 0.6330),
        (41.1914, 1.2706), (41.3791, 2.1402)]


class Proj:
    def __init__(self, lat0, lon0, m_por_px):
        self.lat0, self.lon0, self.k = lat0, lon0, m_por_px
        self.c = math.cos(math.radians(lat0))

    def __call__(self, lat, lon):
        x = (lon - self.lon0) * self.c * 111320 / self.k + W / 2
        y = -(lat - self.lat0) * 110574 / self.k + H / 2
        return x, y

    def geom(self, coords):  # [(lon, lat)] → [(x, y)]
        return [self(la, lo) for lo, la in coords]


def d_linha(g):
    out = []
    for ln in getattr(g, "geoms", [g]):
        if ln.is_empty or ln.length < 1:
            continue
        cs = list(ln.coords)
        out.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in cs))
    return "".join(out)


def d_poli(g):
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or not isinstance(p, Polygon) or p.area < 2:
            continue
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)
            out.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in cs[:-1]) + "Z")
    return "".join(out)


def r1(v):
    return round(v, 1)


# ------------------------------------------------------------------ Espanha
KM_POR_PX = 0.74


def catmull(pts, n=24):
    """Curva suave (Catmull-Rom) pelas estações: o traço da linha, não o trilho exato."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


def espanha():
    P = Proj(41.15, -0.72, KM_POR_PX * 1000)
    quadro = box(-20, -20, W + 20, H + 20)
    fc = json.load(open("_tmp/ne_50m_admin_0_countries.geojson"))
    terras, paises = [], {}
    for f in fc["features"]:
        g = shape(f["geometry"])
        polys = list(getattr(g, "geoms", [g]))
        pp = []
        for p in polys:
            q = Polygon(P.geom(p.exterior.coords), [P.geom(i.coords) for i in p.interiors])
            if q.intersects(quadro):
                pp.append(q.buffer(0).intersection(quadro))
        if pp:
            u = unary_union(pp).simplify(TOL)
            paises[f["properties"]["ADM0_A3"]] = u
            terras.append(u)
    fronteiras = []
    esp = paises["ESP"]
    for k, g in paises.items():
        if k == "ESP":
            continue
        b = esp.boundary.intersection(g.buffer(1.0))
        if not b.is_empty and b.length > 2:
            fronteiras.append(b)
    pts = catmull([P(*c) for c in ROTA])
    out = {
        "largura": W, "altura": H, "km_por_px": KM_POR_PX,
        "terra": d_poli(unary_union(terras)),
        "fronteiras": "".join(d_linha(b.simplify(TOL)) for b in fronteiras),
        "rota": [[r1(x), r1(y)] for x, y in pts],
        "cidades": {k: [r1(v) for v in P(*c)] for k, c in CIDADES.items()},
        "fonte": "Natural Earth 1:50m (domínio público)",
    }
    json.dump(out, open("dados/mapa_espanha.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"espanha: {len(json.dumps(out)) / 1024:.0f} KB · Madrid {out['cidades']['madrid']} · Barcelona {out['cidades']['barcelona']}")


# ------------------------------------------------------------------ Barcelona
def barcelona():
    M_POR_PX = 6.65
    P = Proj(41.3977, 2.1486, M_POR_PX)
    quadro = box(-30, -30, W + 30, H + 30)
    d = json.load(open("_tmp/osm_bcn.json"))
    camadas = {k: [] for k in ["parque", "agua", "estadio", "via_terc", "via_sec", "via_prim"]}

    def linha(geom):
        return LineString(P.geom([(p["lon"], p["lat"]) for p in geom]))

    for e in d["elements"]:
        t = e.get("tags", {})
        if e["type"] == "way" and "geometry" in e:
            g = e["geometry"]
            if len(g) < 2:
                continue
            hw = t.get("highway")
            if hw:
                ln = linha(g).intersection(quadro)
                if ln.is_empty:
                    continue
                if hw in ("motorway", "trunk", "primary", "motorway_link", "trunk_link", "primary_link"):
                    camadas["via_prim"].append(ln)
                elif hw == "secondary":
                    camadas["via_sec"].append(ln)
                elif hw in ("tertiary", "pedestrian"):
                    camadas["via_terc"].append(ln)
                continue
            closed = g[0]["lat"] == g[-1]["lat"] and g[0]["lon"] == g[-1]["lon"] and len(g) >= 4
            if not closed:
                continue
            pol = Polygon(P.geom([(p["lon"], p["lat"]) for p in g])).buffer(0)
            if not pol.intersects(quadro):
                continue
            pol = pol.intersection(quadro)
            if t.get("natural") == "water":
                camadas["agua"].append(pol)
            elif t.get("leisure") == "stadium":
                camadas["estadio"].append(pol)
            elif t.get("leisure") in ("park", "garden") or t.get("landuse") in ("forest", "grass", "recreation_ground", "cemetery") \
                    or t.get("natural") in ("wood",):
                camadas["parque"].append(pol)
        elif e["type"] == "relation":
            linhas_ext = [linha(m["geometry"]) for m in e.get("members", []) if m.get("type") == "way" and m.get("geometry") and m.get("role") != "inner"]
            linhas_int = [linha(m["geometry"]) for m in e.get("members", []) if m.get("type") == "way" and m.get("geometry") and m.get("role") == "inner"]
            ext = unary_union(list(polygonize(unary_union(linhas_ext)))) if linhas_ext else None
            if ext is None or ext.is_empty:
                continue
            if linhas_int:
                inn = unary_union(list(polygonize(unary_union(linhas_int))))
                ext = ext.difference(inn)
            ext = ext.buffer(0)
            if ext.intersects(quadro):
                camadas["parque"].append(ext.intersection(quadro))
    # ruas residenciais em volta do hotel (só aparecem com o mapa aproximado; somem quando ele se afasta, como nos apps de mapa)
    import glob
    import xml.etree.ElementTree as ET
    camadas["via_res"] = []
    nos, vistas = {}, set()
    arqs = sorted(glob.glob("_tmp/osm_ruas/tile_*.osm"))
    for a in arqs:
        for _, el in ET.iterparse(a):
            if el.tag == "node":
                nos[el.get("id")] = (float(el.get("lon")), float(el.get("lat")))
    for a in arqs:
        for _, el in ET.iterparse(a):
            if el.tag != "way":
                continue
            tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
            if tags.get("highway") in ("residential", "unclassified", "living_street", "pedestrian") and el.get("id") not in vistas:
                vistas.add(el.get("id"))
                pts = [nos[n.get("ref")] for n in el.findall("nd") if n.get("ref") in nos]
                if len(pts) >= 2:
                    ln = LineString(P.geom(pts)).intersection(quadro)
                    if not ln.is_empty:
                        camadas["via_res"].append(ln)
            el.clear()
    out = {"largura": W, "altura": H, "m_por_px": M_POR_PX, "fonte": "© OpenStreetMap"}
    for k in ["parque", "agua", "estadio"]:
        u = unary_union([g for g in camadas[k] if not g.is_empty]).simplify(TOL)
        out[k] = d_poli(u)
    for k in ["via_res", "via_terc", "via_sec", "via_prim"]:
        if not camadas[k]:
            out[k] = ""
            continue
        u = unary_union([g for g in camadas[k] if not g.is_empty])
        try:
            from shapely.ops import linemerge
            u = linemerge(u) if u.geom_type == "MultiLineString" else u
        except Exception:
            pass
        out[k] = d_linha(u.simplify(TOL / 2 if k == "via_res" else TOL))  # residenciais: vistas com o mapa aproximado 2,2×
    out["lugares"] = {k: [r1(v) for v in P(*c)] for k, c in LUGARES.items()}
    out["px_por_km"] = r1(1000 / M_POR_PX)
    json.dump(out, open("dados/mapa_bcn.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"barcelona: {len(json.dumps(out)) / 1024:.0f} KB · " + " · ".join(f"{k} {v}" for k, v in out["lugares"].items()))
    for k, c in LUGARES.items():
        if k != "hotel":
            la, lo = LUGARES["hotel"]
            dist = 2 * 6371 * math.asin(math.sqrt(math.sin(math.radians(c[0] - la) / 2) ** 2 + math.cos(math.radians(la)) * math.cos(math.radians(c[0])) * math.sin(math.radians(c[1] - lo) / 2) ** 2))
            print(f"   hotel → {k}: {dist:.2f} km em linha reta")


if __name__ == "__main__":
    espanha()
    barcelona()
