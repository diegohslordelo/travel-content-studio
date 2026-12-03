/**
 * Reel "Quanto custa Barcelona" (reels/barcelona-custo/) · Narrado (Trello, formato 04): a voz do Diego gravada no
 * quarto sobre as imagens do vlog de Barcelona, em tela cheia. Padrão de edição do Diego (CLAUDE.md, 12): corte seco
 * na palavra, legenda que acende palavra a palavra, imagens estáveis e sem tratamento de cor, gancho em letras
 * garrafais (como o da Grand-Place), sem sombreado na base da tela, sem música.
 * Pedido do Diego (03/12/2026): gancho "QUANTO CUSTA BARCELONA?" aparecendo aos poucos com a fala; mapa com o hotel
 * em Gràcia em cores naturais de mapa; animações com fundo de Barcelona; duas versões, com e sem placar de dinheiro.
 * Camadas: vídeos (um por cena, estabilizados e recortados em 9:16 por reels/barcelona-custo/scripts/reel.py) ·
 * cartões de mapa · valores (etiquetas ou placar) · total · legenda · gancho · CTA (DS V2). Tudo vem das props.
 */
import React from "react";
import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, CalculateMetadataFunction, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Placa } from "../ds/Placa";
import { Som, SomMoeda } from "../ds/Som";
import { COR as DS, DUR, FONTE, RAIO, REEL, SOM, SOMBRA, TIPO } from "../ds/tokens";
import { COR, MAPA, TEXTO, TITULO, clamp01, ease, easeBack, easeInOut, lerp } from "./estilo";

type Palavra = { t: string; i: number; f: number };
type Grupo = { p: Palavra[]; ini: number; fim: number };
type Cena = { id: string; ini_q: number; fim_q: number; pre_q: number; video: string; kb: [number, number]; mapa?: "espanha" | "bcn" };
type Valor = { em: number; rotulo: string; valor: string; mais?: string | null; notaMais?: string | null; soma: number; total: number };
type DadosEspanha = { largura: number; altura: number; terra: string; fronteiras: string; rota: [number, number][]; cidades: { madrid: [number, number]; barcelona: [number, number] } };
type DadosBcn = {
  largura: number;
  altura: number;
  parque: string;
  agua: string;
  estadio: string;
  via_res: string;
  via_terc: string;
  via_sec: string;
  via_prim: string;
  lugares: Record<"hotel" | "sagrada" | "guell" | "campnou" | "centro", [number, number]>;
  px_por_km: number;
  fonte: string;
};

export type PropsBarcelona = {
  fps: number;
  largura: number;
  altura: number;
  quadros: number;
  cenas: Cena[];
  gancho: { topo: number; fim: number; linhas: { texto: string; tam: number; em: number; cor?: string | null }[] };
  legendas: Grupo[];
  legendaY: number;
  mapas: { espanha: Record<string, number>; bcn: Record<string, number> };
  mapasDados: { espanha: DadosEspanha | null; bcn: DadosBcn | null };
  valores: Valor[];
  placar: { ligar: number; desligar: number };
  total: { em: number; valorEm: number; reaisEm: number; pessoaEm: number; valor: string; reais: string; fim: number };
  comPlacar: boolean;
  cta: { ini: number; rotulo: string; destino: string; tamanho?: "G" | "M" | "P"; entrada: number };
  mix: { voz_lufs: number; clack_db_rel: number };
  sfx: boolean;
};

export const propsVaziasBarcelona: PropsBarcelona = {
  fps: 30,
  largura: 1080,
  altura: 1920,
  quadros: 30,
  cenas: [],
  gancho: { topo: 300, fim: 0, linhas: [] },
  legendas: [],
  legendaY: 1320,
  mapas: { espanha: {}, bcn: {} },
  mapasDados: { espanha: null, bcn: null },
  valores: [],
  placar: { ligar: 0, desligar: 0 },
  total: { em: 0, valorEm: 0, reaisEm: 0, pessoaEm: 0, valor: "", reais: "", fim: 0 },
  comPlacar: true,
  cta: { ini: 0, rotulo: "", destino: "", entrada: 200 },
  mix: { voz_lufs: -14, clack_db_rel: -6 },
  sfx: false,
};

export const metadadosBarcelona: CalculateMetadataFunction<PropsBarcelona> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

const SOMBRA_TEXTO = "0 2px 3px rgba(0,0,0,0.75), 0 3px 0 rgba(0,0,0,0.35), 0 4px 22px rgba(0,0,0,0.9), 0 0 40px rgba(0,0,0,0.45)";
const SOMBRA_GANCHO = "0 3px 6px rgba(0,0,0,0.6), 0 6px 40px rgba(0,0,0,0.65), 0 0 80px rgba(0,0,0,0.35)";

/** "≈" desenhado: Anton, Inter e Barlow Condensed (latin) não têm o glifo, e o substituto do navegador sai fino e de outra fonte. */
const Aprox: React.FC<{ peso?: number }> = ({ peso = 13 }) => (
  <svg viewBox="0 0 100 100" style={{ width: "0.56em", height: "0.56em", verticalAlign: "-0.02em", marginRight: "0.16em", overflow: "visible" }}>
    {[34, 64].map((y) => (
      <path key={y} d={`M8 ${y + 6} C 24 ${y - 12}, 40 ${y - 12}, 50 ${y} S 76 ${y + 12}, 92 ${y - 6}`} fill="none" stroke="currentColor" strokeWidth={peso} strokeLinecap="round" />
    ))}
  </svg>
);

/** Texto com o "≈" trocado pelo sinal desenhado. */
const Txt: React.FC<{ t: string; peso?: number }> = ({ t, peso }) => {
  const partes = t.split("≈");
  return (
    <>
      {partes.map((x, i) => (
        <React.Fragment key={i}>
          {i > 0 && <Aprox peso={peso} />}
          {i > 0 ? x.replace(/^\s+/, "") : x}
        </React.Fragment>
      ))}
    </>
  );
};

// ------------------------------------------------------------------ vídeo de cada cena
const CenaVideo: React.FC<{ p: PropsBarcelona; c: Cena }> = ({ p, c }) => {
  const q = useCurrentFrame();
  const dur = (c.fim_q - c.ini_q) / p.fps;
  const t = q / p.fps;
  const z = lerp(t, 0, dur, c.kb[0], c.kb[1], clamp01);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {/* imagem do vlog sem tratamento de cor (CLAUDE.md, 12): só recorte, estabilização e aproximação lenta */}
      <AbsoluteFill style={{ scale: String(z) }}>
        <Video src={staticFile(c.video)} muted style={{ width: p.largura, height: p.altura }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ legenda e gancho (iguais aos do Reel da Disney)
const mistura = (k: number) => {
  const a = [255, 255, 255];
  const b = [0xe0, 0xae, 0x5c];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(",")})`;
};

/** Legenda que acende com a voz: o grupo (1 a 4 palavras) aparece branco e cada palavra fica âmbar quando é dita. */
const Legenda: React.FC<{ p: PropsBarcelona; tS: number }> = ({ p, tS }) => {
  const g = p.legendas.find((x) => tS >= x.ini && tS < x.fim);
  if (!g) return null;
  const e = ease((tS - g.ini) / 0.12);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: p.legendaY,
        translate: "0 -50%",
        textAlign: "center",
        padding: "0 90px",
        font: `800 66px ${TEXTO}`,
        lineHeight: 1.1,
        // sem sombreado na base da tela e sem caixa: só a sombra nas letras (Diego, 19/11/2026)
        textShadow: SOMBRA_TEXTO,
        scale: String(0.94 + 0.06 * e),
        opacity: e,
        whiteSpace: "nowrap",
      }}
    >
      {g.p.map((w, i) => {
        const k = ease((tS - w.i + 0.02) / 0.08);
        const atual = tS >= w.i && tS < w.f;
        return (
          <span key={i} style={{ color: k >= 1 ? COR.ambar : k <= 0 ? COR.branco : mistura(k), display: "inline-block", translate: `0 ${atual ? -3 : 0}px` }}>
            {(i ? " " : "") + w.t}
          </span>
        );
      })}
    </div>
  );
};

/** Gancho: "QUANTO / CUSTA / BARCELONA?" em letras garrafais (Anton, x 72); cada linha entra quando é dita. */
const Gancho: React.FC<{ p: PropsBarcelona; tS: number }> = ({ p, tS }) => {
  const g = p.gancho;
  if (!g.linhas.length || tS >= g.fim) return null;
  const sai = lerp(tS, g.fim - 0.08, g.fim, 1, 0, clamp01);
  return (
    <div style={{ opacity: sai }}>
      <div style={{ position: "absolute", left: 72, right: 72, top: g.topo, textShadow: SOMBRA_GANCHO }}>
        {g.linhas.map((l, k) => {
          const e = ease((tS - l.em) / 0.16);
          return (
            <div key={k} style={{ font: `400 ${l.tam}px ${TITULO}`, lineHeight: 1.02, color: l.cor ?? COR.branco, opacity: e, translate: `0 ${(1 - e) * 24}px` }}>
              {l.texto}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ cartão de mapa (fundo: a imagem de Barcelona da cena)
const CARTAO = { x: 72, y: 392, w: 872, h: 840, raio: 28 };

const Cartao: React.FC<{ tS: number; ini: number; fim: number; children: React.ReactNode }> = ({ tS, ini, fim, children }) => {
  if (tS < ini || tS >= fim) return null;
  const e = ease((tS - ini) / 0.38);
  const s = clamp01((tS - (fim - 0.2)) / 0.2);
  return (
    <div
      style={{
        position: "absolute",
        left: CARTAO.x,
        top: CARTAO.y,
        width: CARTAO.w,
        height: CARTAO.h,
        borderRadius: CARTAO.raio,
        overflow: "hidden",
        boxShadow: "0 18px 50px rgba(0,0,0,0.45), 0 4px 12px rgba(0,0,0,0.3)",
        opacity: Math.min(e, 1 - s),
        translate: `0 ${(1 - e) * 70 - s * 24}px`,
        scale: String(0.96 + 0.04 * e),
      }}
    >
      {children}
    </div>
  );
};

/** Etiqueta branca de lugar no mapa (como as do app de mapas), entra com leve passada do ponto. */
const Rotulo: React.FC<{ x: number; y: number; texto: string; t: number; lado?: "dir" | "esq" | "cima" | "baixo"; destaque?: boolean; s?: number }> = ({
  x,
  y,
  texto,
  t,
  lado = "dir",
  destaque = false,
  s = 1,
}) => {
  if (t < 0) return null;
  const e = easeBack(t / 0.32);
  const op = clamp01(t / 0.12);
  const fs = destaque ? 30 : 27;
  const desloc = { dir: [22, 0], esq: [-22, 0], cima: [0, -30], baixo: [0, 30] }[lado];
  const ancora = { dir: "0% -50%", esq: "-100% -50%", cima: "-50% -100%", baixo: "-50% 0%" }[lado];
  return (
    <div
      style={{
        position: "absolute",
        left: x + desloc[0] * s,
        top: y + desloc[1] * s,
        translate: ancora,
        opacity: op,
        scale: String(0.7 + 0.3 * e),
        transformOrigin: lado === "dir" ? "left center" : lado === "esq" ? "right center" : lado === "cima" ? "center bottom" : "center top",
        background: destaque ? COR.preto : COR.branco,
        color: destaque ? COR.branco : COR.preto,
        font: `800 ${fs}px ${TEXTO}`,
        padding: destaque ? "10px 18px" : "8px 15px",
        borderRadius: 14,
        whiteSpace: "nowrap",
        boxShadow: "0 3px 10px rgba(0,0,0,0.22)",
      }}
    >
      {texto}
    </div>
  );
};

const comprimento = (pts: [number, number][]) => pts.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]), 0);

/** Pedaço inicial de uma linha (fração p do comprimento) e a ponta. */
const parcial = (pts: [number, number][], p: number): { d: string; ponta: [number, number] } => {
  const total = comprimento(pts);
  let falta = total * clamp01(p);
  const out: [number, number][] = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const seg = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (falta >= seg) {
      out.push(pts[i]);
      falta -= seg;
    } else {
      const k = seg ? falta / seg : 0;
      out.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k]);
      break;
    }
  }
  return { d: "M" + out.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(" L"), ponta: out[out.length - 1] };
};

/** Ponto da cidade (círculo escuro com borda branca), entra com passada do ponto. */
const Ponto: React.FC<{ x: number; y: number; t: number; r?: number; cor?: string }> = ({ x, y, t, r = 11, cor = COR.preto }) => {
  if (t < 0) return null;
  const e = easeBack(t / 0.28);
  return <circle cx={x} cy={y} r={r * (0.4 + 0.6 * e)} fill={cor} stroke={COR.branco} strokeWidth={4} opacity={clamp01(t / 0.08)} />;
};

/** Mapa do deslocamento: Madrid → Barcelona de trem, a linha se desenha com um ponto andando nela. */
const MapaEspanha: React.FC<{ p: PropsBarcelona; tS: number; ini: number; fim: number }> = ({ p, tS, ini, fim }) => {
  const d = p.mapasDados.espanha;
  const m = p.mapas.espanha;
  if (!d) return null;
  const [mx, my] = d.cidades.madrid;
  const [bx, by] = d.cidades.barcelona;
  const prog = easeInOut((tS - m.rota_ini) / (m.rota_fim - m.rota_ini));
  const { d: rota, ponta } = parcial(d.rota, prog);
  const z = lerp(tS, ini, fim, 1.0, 1.06, clamp01); // aproximação lenta do mapa
  return (
    <Cartao tS={tS} ini={ini} fim={fim}>
      <div style={{ position: "absolute", inset: 0, scale: String(z), transformOrigin: "50% 50%" }}>
        <svg width={d.largura} height={d.altura} viewBox={`0 0 ${d.largura} ${d.altura}`} style={{ position: "absolute", inset: 0 }}>
          <rect width={d.largura} height={d.altura} fill={MAPA.agua} />
          <path d={d.terra} fill={MAPA.terra} />
          <path d={d.fronteiras} fill="none" stroke="#A39C91" strokeWidth={1.8} strokeDasharray="7 5" />
          {prog > 0 && (
            <>
              <path d={rota} fill="none" stroke={COR.branco} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
              <path d={rota} fill="none" stroke={COR.ambar} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
            </>
          )}
          <Ponto x={mx} y={my} t={tS - m.madrid} />
          <Ponto x={bx} y={by} t={tS - m.barcelona} />
          {prog > 0 && prog < 1 && <circle cx={ponta[0]} cy={ponta[1]} r={12} fill={COR.ambar} stroke={COR.branco} strokeWidth={4} />}
        </svg>
        <Rotulo x={mx} y={my} texto="Madrid" t={tS - m.madrid} lado="baixo" destaque />
        <Rotulo x={bx} y={by} texto="Barcelona" t={tS - m.barcelona} lado="cima" destaque />
      </div>
      <Credito texto="Natural Earth" />
    </Cartao>
  );
};

const Credito: React.FC<{ texto: string }> = ({ texto }) => (
  <div style={{ position: "absolute", right: 14, bottom: 10, font: `800 15px ${TEXTO}`, color: "rgba(60,55,50,0.6)" }}>{texto}</div>
);

/** Pin do hotel: gota âmbar com miolo branco (o ponto de partida do mapa). */
const PinHotel: React.FC<{ x: number; y: number; t: number; s: number }> = ({ x, y, t, s }) => {
  if (t < 0) return null;
  const e = easeBack(t / 0.32);
  const k = (0.3 + 0.7 * e) / s;
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`} opacity={clamp01(t / 0.08)}>
      <ellipse cx={0} cy={2} rx={10} ry={4} fill="rgba(0,0,0,0.25)" />
      <path d="M0 0 C-8 -14 -24 -26 -24 -44 A24 24 0 1 1 24 -44 C24 -26 8 -14 0 0Z" fill={COR.ambar} stroke={COR.branco} strokeWidth={4} />
      <circle cx={0} cy={-44} r={9} fill={COR.branco} />
    </g>
  );
};

/** Mapa de Barcelona: o hotel em Gràcia, depois o mapa se afasta e aparecem os pontos turísticos e o centro. */
const MapaBcn: React.FC<{ p: PropsBarcelona; tS: number; ini: number; fim: number }> = ({ p, tS, ini, fim }) => {
  const d = p.mapasDados.bcn;
  const m = p.mapas.bcn;
  if (!d) return null;
  const L = d.lugares;
  const [hx, hy] = L.hotel;
  const ZOOM = 2.2;
  const pz = easeInOut((tS - m.afastar) / 0.9);
  const s = ZOOM + (1 - ZOOM) * pz;
  // centro da vista: do hotel (perto) ao centro do cartão (longe)
  const cx = hx + (d.largura / 2 - hx) * pz;
  const cy = hy + (d.altura / 2 - hy) * pz;
  const tx = d.largura / 2 - cx * s;
  const ty = d.altura / 2 - cy * s;
  const tela = (x: number, y: number): [number, number] => [x * s + tx, y * s + ty];
  const opRes = clamp01((s - 1.35) / (ZOOM - 1.35)); // ruas do bairro somem ao afastar
  const gr = 1 + 0.5 * clamp01((s - 1) / (ZOOM - 1)); // ruas mais grossas com o mapa aproximado
  const destinos: { k: keyof DadosBcn["lugares"]; nome: string; lado: "dir" | "esq" | "cima" | "baixo" }[] = [
    { k: "guell", nome: "Parque Güell", lado: "cima" },
    { k: "sagrada", nome: "Sagrada Família", lado: "cima" },
    { k: "centro", nome: "Centro", lado: "baixo" },
    { k: "campnou", nome: "Camp Nou", lado: "cima" },
  ];
  const PASSO = 0.36;
  const [hsx, hsy] = tela(hx, hy);
  const escala = clamp01((tS - (m.afastar + 0.9)) / 0.3);
  return (
    <Cartao tS={tS} ini={ini} fim={fim}>
      <svg width={d.largura} height={d.altura} viewBox={`0 0 ${d.largura} ${d.altura}`} style={{ position: "absolute", inset: 0 }}>
        <rect width={d.largura} height={d.altura} fill={MAPA.terra} />
        <g transform={`translate(${tx} ${ty}) scale(${s})`}>
          <path d={d.parque} fill={MAPA.parque} />
          <path d={d.agua} fill={MAPA.agua} />
          <path d={d.estadio} fill="#E2DACB" />
          <g fill="none" strokeLinecap="round" strokeLinejoin="round">
            {/* ruas do bairro: só com o mapa aproximado (somem ao afastar, como nos apps de mapa) */}
            {opRes > 0 && (
              <g opacity={opRes}>
                <path d={d.via_res} stroke={MAPA.contorno} strokeWidth={3.2 * gr} vectorEffect="non-scaling-stroke" />
                <path d={d.via_res} stroke={MAPA.rua} strokeWidth={2.0 * gr} vectorEffect="non-scaling-stroke" />
              </g>
            )}
            <path d={d.via_terc} stroke={MAPA.contorno} strokeWidth={3.4 * gr} vectorEffect="non-scaling-stroke" />
            <path d={d.via_sec} stroke={MAPA.contorno} strokeWidth={4.8 * gr} vectorEffect="non-scaling-stroke" />
            <path d={d.via_prim} stroke={MAPA.contorno} strokeWidth={6 * gr} vectorEffect="non-scaling-stroke" />
            <path d={d.via_terc} stroke={MAPA.rua} strokeWidth={2.2 * gr} vectorEffect="non-scaling-stroke" />
            <path d={d.via_sec} stroke={MAPA.rua} strokeWidth={3.4 * gr} vectorEffect="non-scaling-stroke" />
            <path d={d.via_prim} stroke={MAPA.avenida} strokeWidth={4.6 * gr} vectorEffect="non-scaling-stroke" />
          </g>
        </g>
        {/* linhas tracejadas do hotel até cada lugar (sem número na tela: só o que está na fala) */}
        {destinos.map((o, i) => {
          const t0 = m.pontos + i * PASSO;
          const pr = easeInOut((tS - t0) / 0.42);
          if (pr <= 0) return null;
          const [x1, y1] = tela(...L[o.k]);
          return (
            <line
              key={o.k}
              x1={hsx}
              y1={hsy}
              x2={hsx + (x1 - hsx) * pr}
              y2={hsy + (y1 - hsy) * pr}
              stroke={COR.preto}
              strokeOpacity={0.75}
              strokeWidth={4}
              strokeDasharray="12 9"
              strokeLinecap="round"
            />
          );
        })}
        {destinos.map((o, i) => {
          const [x1, y1] = tela(...L[o.k]);
          return <Ponto key={o.k} x={x1} y={y1} t={tS - (m.pontos + i * PASSO + 0.36)} />;
        })}
        <PinHotel x={hsx} y={hsy} t={tS - m.hotel} s={1} />
        {/* escala do mapa (1 km), depois que o mapa se afasta */}
        {escala > 0 && (
          <g opacity={escala} transform={`translate(28 ${d.altura - 40})`}>
            <rect x={-8} y={-30} width={d.px_por_km + 16} height={46} rx={10} fill="rgba(255,255,255,0.85)" />
            <path d={`M0 0 V8 H${d.px_por_km} V0`} fill="none" stroke="#4A453F" strokeWidth={3} />
          </g>
        )}
      </svg>
      {escala > 0 && (
        <div style={{ position: "absolute", left: 28 + d.px_por_km / 2, top: d.altura - 66, translate: "-50% 0", opacity: escala, font: `800 20px ${TEXTO}`, color: "#4A453F" }}>
          1 km
        </div>
      )}
      {/* nome do bairro, como no app de mapas */}
      <div
        style={{
          position: "absolute",
          left: hsx,
          top: hsy + 34 * (1 + (ZOOM - s) * 0),
          translate: "-50% 0",
          font: `800 ${Math.round(22 + 6 * (s - 1) / (ZOOM - 1))}px ${TEXTO}`,
          letterSpacing: 4,
          color: "rgba(110,100,90,0.85)",
          textShadow: "0 0 4px #F2EFE9, 0 0 8px #F2EFE9",
          opacity: clamp01((tS - ini - 0.2) / 0.3),
        }}
      >
        GRÀCIA
      </div>
      <Rotulo x={hsx} y={hsy - 56} texto="Aparthotel Silver" t={tS - m.hotel - 0.12} lado="cima" destaque />
      {destinos.map((o, i) => {
        const [x1, y1] = tela(...L[o.k]);
        return <Rotulo key={o.k} x={x1} y={y1} texto={o.nome} t={tS - (m.pontos + i * PASSO + 0.4)} lado={o.lado} />;
      })}
      <Credito texto={d.fonte} />
    </Cartao>
  );
};

// ------------------------------------------------------------------ valores: etiqueta (sem placar) ou placar de dinheiro (com placar)
const fmt = (v: number) => "€ " + v.toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, ".");

const janelaValor = (vs: Valor[], tS: number, fimMax: number): { v: Valor; ini: number; fim: number } | null => {
  for (let i = vs.length - 1; i >= 0; i--) {
    const ini = vs[i].em;
    const prox = i + 1 < vs.length ? vs[i + 1].em : Infinity;
    const fim = Math.min(prox, ini + 2.6, fimMax);
    if (tS >= ini && tS < fim) return { v: vs[i], ini, fim };
    if (tS >= ini) return null;
  }
  return null;
};

/** Etiqueta de valor no formato do perfil: rótulo em Inter 800 e valor em Anton âmbar, sobre um fundo escuro. */
const Etiqueta: React.FC<{ rotulo: string; valor: string; tS: number; ini: number; fim: number }> = ({ rotulo, valor, tS, ini, fim }) => {
  const e = ease((tS - ini) / 0.18);
  const s = clamp01((tS - (fim - 0.15)) / 0.15);
  return (
    <div
      style={{
        display: "inline-flex",
        flexDirection: "column",
        justifyContent: "center",
        height: 96,
        padding: "0 24px",
        background: "rgba(11,10,9,0.88)",
        borderRadius: 20,
        boxShadow: "0 6px 18px rgba(0,0,0,0.35)",
        opacity: Math.min(e, 1 - s),
        translate: `${(1 - e) * -24}px 0`,
        whiteSpace: "nowrap",
      }}
    >
      <div style={{ font: `800 22px ${TEXTO}`, letterSpacing: 1.5, color: "rgba(255,255,255,0.82)", lineHeight: 1.1 }}>{rotulo}</div>
      <div style={{ font: `400 50px ${TITULO}`, color: COR.ambar, lineHeight: 1.05 }}>
        <Txt t={valor} />
      </div>
    </div>
  );
};

/** Dígito que gira do valor anterior para o novo (assinatura GIRO do Placar, DS V2 2.5). */
const Digito: React.FC<{ antes: string; agora: string; p: number; flash: boolean }> = ({ antes, agora, p, flash }) => {
  const mudou = antes !== agora;
  return (
    <span style={{ display: "inline-block", position: "relative", overflow: "hidden", height: "1em", lineHeight: "1em", verticalAlign: "top" }}>
      <span style={{ display: "block", visibility: "hidden" }}>{agora === " " ? "0" : agora}</span>
      {mudou && p < 1 && <span style={{ position: "absolute", left: 0, top: 0, translate: `0 ${-p * 100}%` }}>{antes}</span>}
      <span style={{ position: "absolute", left: 0, top: 0, translate: `0 ${mudou ? (1 - p) * 100 : 0}%`, color: flash ? DS.amarelo300 : undefined }}>{agora}</span>
    </span>
  );
};

/**
 * Placar de dinheiro (pedido do Diego, 03/12/2026): o painel do Placar do Dia do DS V2 (2.5: grafite, PD Placar 56 px
 * amarelo, giro dos dígitos) só com o gasto, sem o tempo; soma por pessoa. Na soma, os dígitos giram (80 ms) e o
 * valor pisca amarelo 300 por 1 quadro; ao lado, a etiqueta do que entrou.
 */
const PlacarDinheiro: React.FC<{ p: PropsBarcelona; tS: number }> = ({ p, tS }) => {
  const { fps } = useVideoConfig();
  const { ligar, desligar } = p.placar;
  if (tS < ligar || tS >= desligar + DUR.tick / 1000) return null;
  const somas = p.valores.filter((v) => v.soma > 0);
  let i = -1;
  while (i + 1 < somas.length && tS >= somas[i + 1].em) i++;
  const atual = i >= 0 ? somas[i].total : 0;
  const anterior = i >= 1 ? somas[i - 1].total : 0;
  const desde = i >= 0 ? tS - somas[i].em : tS - ligar;
  const dur = (i >= 0 ? DUR.tick : DUR.base) / 1000;
  const pr = clamp01(desde / dur);
  const pg = 1 - Math.pow(1 - pr, 3);
  const sA = fmt(atual);
  const sB = i >= 0 ? fmt(anterior) : sA.replace(/[0-9]/g, "0");
  const n = Math.max(sA.length, sB.length);
  const a = sA.padStart(n, " ");
  const b = sB.padStart(n, " ");
  const flash = i >= 0 && desde >= 0 && desde < 1 / fps;
  // liga em 80 ms com 1 quadro de flicker (DS 2.5)
  const dl = tS - ligar;
  let op = clamp01(dl / (DUR.tick / 1000));
  if (dl >= DUR.tick / 1000 && dl < DUR.tick / 1000 + 1 / fps) op = 0.4;
  op *= 1 - clamp01((tS - desligar) / (DUR.tick / 1000));
  // no total, o placar vai para o centro e cresce
  const pt = easeInOut((tS - p.total.em) / 0.5);
  const ESC = 2.1;
  const janela = tS < p.total.em ? janelaValor(p.valores, tS, p.total.em) : null;
  const k = 1 + (ESC - 1) * pt;
  return (
    <div style={{ position: "absolute", left: lerp(pt, 0, 1, REEL.seguroEsq, 540, (x) => x), top: lerp(pt, 0, 1, REEL.placarY, 560, (x) => x), display: "flex", alignItems: "center", gap: 16 }}>
      <div
        style={{
          height: 96,
          display: "inline-flex",
          alignItems: "center",
          padding: "0 28px",
          background: DS.grafite,
          borderRadius: RAIO.tag,
          boxShadow: `${SOMBRA.placa}, inset 0 0 0 2px rgba(255,255,255,.08)`,
          color: DS.amarelo,
          fontFamily: FONTE.dados,
          fontWeight: 700,
          fontSize: TIPO.data.fontSize,
          lineHeight: 1,
          fontVariantNumeric: "tabular-nums",
          opacity: op,
          whiteSpace: "pre",
          // no total: centrado no canvas (x 540); o deslocamento em % é da largura sem escala, por isso × k
          transformOrigin: "left top",
          translate: `${-50 * k * pt}% 0`,
          scale: String(k),
        }}
      >
        {a.split("").map((c, j) => (
          <Digito key={j} antes={b[j] === " " ? "" : b[j]} agora={c === " " ? "" : c} p={pg} flash={flash} />
        ))}
      </div>
      {janela && (
        <Etiqueta
          rotulo={janela.v.soma > 0 ? janela.v.rotulo + (janela.v.notaMais ? ` · ${janela.v.notaMais}` : "") : janela.v.rotulo}
          valor={janela.v.soma > 0 ? (janela.v.mais ?? janela.v.valor) : janela.v.valor}
          tS={tS}
          ini={janela.ini}
          fim={janela.fim}
        />
      )}
    </div>
  );
};

/** Sem placar: só a etiqueta de cada valor dito, no lugar do placar. */
const Etiquetas: React.FC<{ p: PropsBarcelona; tS: number }> = ({ p, tS }) => {
  const j = janelaValor(p.valores, tS, p.total.em);
  if (!j) return null;
  return (
    <div style={{ position: "absolute", left: REEL.seguroEsq, top: REEL.placarY }}>
      <Etiqueta rotulo={j.v.rotulo} valor={j.v.valor} tS={tS} ini={j.ini} fim={j.fim} />
    </div>
  );
};

/** Moedas das somas do placar (DS: máquina de moeda em toda soma; intervalo mínimo de 1,5 s entre efeitos). */
const MoedasPlacar: React.FC<{ p: PropsBarcelona }> = ({ p }) => {
  let ultimo = -Infinity;
  const ems: number[] = [];
  p.valores.forEach((v) => {
    if (v.soma <= 0) return;
    if (v.em * 1000 - ultimo < SOM.intervaloMin) return;
    ems.push(v.em * 1000);
    ultimo = v.em * 1000;
  });
  return (
    <>
      {ems.map((em, k) => (
        <SomMoeda key={k} em={em} refLufs={p.mix.voz_lufs} />
      ))}
    </>
  );
};

/** Total: "€455 por pessoa ≈ R$ 2.750" em letras grandes (Anton), no tempo da fala. Com placar, o próprio placar vira o número. */
const Total: React.FC<{ p: PropsBarcelona; tS: number }> = ({ p, tS }) => {
  const t = p.total;
  if (tS < t.em || tS >= t.fim) return null;
  const sai = 1 - clamp01((tS - (t.fim - 0.12)) / 0.12);
  const linha = (em: number) => ({ opacity: ease((tS - em) / 0.16) * sai, translate: `0 ${(1 - ease((tS - em) / 0.16)) * 24}px` });
  const porPessoa = t.pessoaEm;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: p.comPlacar ? 790 : 470, textAlign: "center", textShadow: SOMBRA_GANCHO }}>
      {!p.comPlacar && <div style={{ font: `400 300px ${TITULO}`, lineHeight: 1, color: COR.ambar, ...linha(t.valorEm) }}>{t.valor}</div>}
      <div style={{ font: `800 48px ${TEXTO}`, letterSpacing: 3, color: COR.branco, marginTop: p.comPlacar ? 0 : 6, ...linha(porPessoa) }}>POR PESSOA</div>
      <div style={{ font: `400 132px ${TITULO}`, lineHeight: 1.1, color: COR.branco, marginTop: 18, ...linha(t.reaisEm) }}>
        <Txt t={t.reais} peso={12} />
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ composição
export const ReelBarcelona: React.FC<PropsBarcelona> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.cenas.length) return <AbsoluteFill style={{ background: COR.preto }} />;
  const tS = q / fps;
  const ctaQ = Math.round(p.cta.ini * fps);
  const cenaMapa = (m: "espanha" | "bcn") => p.cenas.find((c) => c.mapa === m);
  const me = cenaMapa("espanha");
  const mb = cenaMapa("bcn");
  return (
    <AbsoluteFill style={{ background: COR.preto }}>
      {p.cenas.map((c) => (
        <Sequence key={c.id} from={c.ini_q} durationInFrames={c.fim_q - c.ini_q} premountFor={30} name={c.id}>
          <CenaVideo p={p} c={c} />
        </Sequence>
      ))}
      {me && <MapaEspanha p={p} tS={tS} ini={me.ini_q / fps} fim={me.fim_q / fps} />}
      {mb && <MapaBcn p={p} tS={tS} ini={mb.ini_q / fps} fim={mb.fim_q / fps} />}
      {p.comPlacar ? <PlacarDinheiro p={p} tS={tS} /> : <Etiquetas p={p} tS={tS} />}
      <Total p={p} tS={tS} />
      <Legenda p={p} tS={tS} />
      <Gancho p={p} tS={tS} />
      {/* CTA: DS V2 (2.7: placa pequena de direção com verbo + módulo de seta; Chegada; clack) */}
      <Sequence from={ctaQ} name="CTA (DS V2)">
        <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} modulo="seta" tamanho={p.cta.tamanho ?? "G"} entrada={p.cta.entrada} />
        <Som nome="clack" em={p.cta.entrada + 280} relDb={p.mix.clack_db_rel} refLufs={p.mix.voz_lufs} />
      </Sequence>
      {p.comPlacar && <MoedasPlacar p={p} />}
      <Audio src={staticFile("voz.wav")} />
      {p.sfx && <Audio src={staticFile("sfx.wav")} />}
    </AbsoluteFill>
  );
};
