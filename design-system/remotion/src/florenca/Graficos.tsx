/**
 * Animações do Reel "Florença não quer você lá" (reels/florenca-nao-quer-voce/), na linguagem do formato tela dividida
 * (traço papel, destaque âmbar), a mesma dos Reels de Paris e da Disney.
 * Pedido do Diego (01/12/2026): animação nunca no fundo preto; sempre sobre uma imagem de Florença em opacidade.
 * Nada aqui se passa por foto: gato, relógio, mapa, ônibus, barraca e medalha são desenho; o print da La Nazione é a
 * página real, só recortada. Só se escreve na tela o que a fala diz (FORMATOS_REELS 6). O DS V2 não entra aqui.
 */
import React from "react";
import { evolvePath } from "@remotion/paths";
import { Img, staticFile } from "remotion";
import { PALETA, SOMBRA_TEXTO, TEXTO, TITULO, clamp, ease, easeInOut, lerp } from "./estilo";

const PAPEL = PALETA.papel;
const AMBAR = PALETA.ambar;
const FUNDO = PALETA.fundo;

/** Recuo com sobra (pouso de objeto que cai): passa 6% e volta. */
export const pouso = (p: number) => {
  const x = clamp(p);
  if (x < 0.7) return ease(x / 0.7) * 1.06;
  return 1.06 - 0.06 * easeInOut((x - 0.7) / 0.3);
};
/** Entrada com "pop" (escala 0 → 112% → 100%). */
export const pop = (p: number) => {
  const x = clamp(p);
  if (x <= 0) return 0;
  return x < 0.6 ? ease(x / 0.6) * 1.12 : 1.12 - 0.12 * easeInOut((x - 0.6) / 0.4);
};

// ---------------------------------------------------------------- fundo e rótulos
/**
 * Fundo das animações: uma imagem de Florença (quadro do acervo do Diego) em opacidade sobre a base escura,
 * sem grade de cor; só um desfoque leve para o desenho e o texto lerem por cima.
 */
export const FundoImg: React.FC<{ src?: string; t: number; h?: number; opacidade?: number }> = ({ src, t, h = 900, opacidade = 0.5 }) => (
  <div style={{ position: "absolute", inset: 0, background: FUNDO, overflow: "hidden" }}>
    {src && (
      <Img
        src={staticFile(src)}
        style={{
          position: "absolute",
          left: -40,
          top: -40,
          width: 1160,
          height: h + 80,
          objectFit: "cover",
          opacity: opacidade,
          filter: "blur(3px)",
          scale: String(1.03 + 0.03 * clamp(t / 5)),
        }}
      />
    )}
  </div>
);

export type Linha = { texto: string; em: number; ate?: number; tam?: number; cor?: "ambar" | "branco" | "vermelho" | "papel"; fonte?: "titulo" | "texto" };

/** Bloco de rótulos: cada linha sobe de trás de uma máscara no instante da palavra (como o letreiro do formato). */
export const Rotulos: React.FC<{ t: number; x: number; y: number; w: number; linhas: Linha[]; alinhar?: "left" | "center" }> = ({
  t,
  x,
  y,
  w,
  linhas,
  alinhar = "left",
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: alinhar, textShadow: SOMBRA_TEXTO }}>
    {linhas.map((l, i) => {
      const e = ease((t - l.em) / 0.18);
      const s = 1 - ease((t - (l.ate ?? Infinity)) / 0.18);
      if (e <= 0 || s <= 0) return null;
      const cor = l.cor === "ambar" ? AMBAR : l.cor === "vermelho" ? PALETA.vermelho : l.cor === "papel" ? PAPEL : PALETA.branco;
      const fonte = l.fonte === "texto" ? `800 ${l.tam ?? 40}px ${TEXTO}` : `400 ${l.tam ?? 96}px ${TITULO}`;
      return (
        <div key={i} style={{ overflow: "hidden", paddingTop: 24, marginTop: -24 }}>
          <div
            style={{
              font: fonte,
              lineHeight: 1.0,
              letterSpacing: l.fonte === "texto" ? "0.12em" : undefined,
              color: cor,
              translate: `0 ${(1 - e) * 100}%`,
              opacity: s,
            }}
          >
            {l.texto}
          </div>
        </div>
      );
    })}
  </div>
);

// ---------------------------------------------------------------- print que cai (comprovação)
export type Marca = { r: [number, number, number, number]; em: number };
/** Print real (La Nazione) cai na metade de cima, quica e assenta; marca-texto âmbar nas palavras ditas. */
export const PrintCai: React.FC<{
  t: number;
  src: string;
  w0: number;
  h0: number;
  W: number;
  x: number;
  y: number;
  marcas: Marca[];
  linhas: Linha[];
  colX: number;
  colY: number;
  colW: number;
  fundo?: string;
}> = ({ t, src, w0, h0, W, x, y, marcas, linhas, colX, colY, colW, fundo }) => {
  const esc = W / w0;
  const H = Math.round(h0 * esc);
  const queda = pouso(t / 0.5);
  const yy = lerp(queda, 0, 1, -H - 80, y, (v) => v);
  const giro = (1 - clamp(t / 0.5)) * -6;
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <div
        style={{
          position: "absolute",
          left: x,
          top: yy,
          width: W,
          height: H,
          rotate: `${giro}deg`,
          borderRadius: 16,
          overflow: "hidden",
          boxShadow: "0 40px 90px rgba(0,0,0,0.7)",
          border: "3px solid rgba(236,229,216,0.85)",
        }}
      >
        <Img src={staticFile(src)} style={{ width: W, height: H }} />
        {marcas.map((m, i) => {
          const k = easeInOut((t - m.em) / 0.35);
          if (k <= 0) return null;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: m.r[0] * esc - 3,
                top: m.r[1] * esc - 2,
                width: (m.r[2] * esc + 6) * k,
                height: m.r[3] * esc + 4,
                background: "rgba(224,174,92,0.28)",
                border: `3px solid ${AMBAR}`,
                boxShadow: "0 0 18px rgba(224,174,92,0.6)",
                borderRadius: 5,
              }}
            />
          );
        })}
      </div>
      <Rotulos t={t} x={colX} y={colY} w={colW} linhas={linhas} alinhar="center" />
    </div>
  );
};

// ---------------------------------------------------------------- 1 morador × 10 turistas
const Boneco: React.FC<{ cor: string; s?: number }> = ({ cor, s = 1 }) => (
  <g transform={`scale(${s})`}>
    <circle cx={0} cy={-78} r={20} fill={cor} />
    <path d="M-26 -50 Q 0 -60 26 -50 L 30 10 L 14 10 L 10 -20 L 6 60 L -6 60 L -10 -20 L -14 10 L -30 10 Z" fill={cor} />
  </g>
);

/** "Isso dá mais de 10 turistas por morador": um morador âmbar e, na palavra "10", dez turistas que pulam ao redor. */
export const Moradores: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const m10 = marcos.dez ?? 0.5;
  const pos: [number, number][] = [
    [150, 470], [270, 420], [390, 470], [510, 420], [630, 470],
    [150, 690], [270, 640], [390, 690], [510, 640], [630, 690],
  ];
  const em = pop((t - 0.05) / 0.3);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(860 640) scale(${em * 1.6})`}>
          <Boneco cor={AMBAR} />
        </g>
        {pos.map(([x, y], i) => {
          const e = pop((t - m10 - i * 0.05) / 0.28);
          if (e <= 0) return null;
          return (
            <g key={i} transform={`translate(${x} ${y}) scale(${e})`}>
              <Boneco cor={PAPEL} s={0.95} />
            </g>
          );
        })}
      </svg>
      <Rotulos t={t} x={60} y={250} w={960} linhas={linhas} alinhar="center" />
    </div>
  );
};

// ---------------------------------------------------------------- três pulos do gato (Florença em traço)
/** Silhueta de Florença em traço: Campanário, cúpula do Duomo e a torre do Palazzo Vecchio. */
const SKYLINE =
  "M0 820 L90 820 L90 700 L150 700 L150 820 " +
  // Campanário de Giotto
  "L210 820 L210 420 L222 420 L222 380 L290 380 L290 420 L302 420 L302 820 " +
  "L340 820 L340 640 L400 640 L400 600 " +
  // cúpula do Duomo (tambor, cúpula e lanterna)
  "L420 600 L420 540 L440 540 C 450 430, 500 360, 545 345 L545 300 L555 280 L565 300 L565 345 C 610 360, 660 430, 670 540 L690 540 L690 600 " +
  "L710 600 L710 640 L770 640 L770 820 " +
  // torre do Palazzo Vecchio
  "L820 820 L820 560 L870 560 L870 400 L860 400 L860 380 L920 380 L920 400 L910 400 L910 560 L960 560 L960 820 L1080 820";
const POUSOS3: [number, number][] = [
  [60, 816],
  [256, 376],
  [555, 276],
  [890, 376],
];

const GatoSentado: React.FC<{ cor: string }> = ({ cor }) => (
  <g>
    <path d="M-30 0 C -34 -30, -26 -58, 0 -62 C 26 -58, 34 -30, 30 0 Z" fill={cor} />
    <circle cx={0} cy={-74} r={22} fill={cor} />
    <path d="M-20 -86 L-17 -112 L-4 -94 Z" fill={cor} />
    <path d="M20 -86 L17 -112 L4 -94 Z" fill={cor} />
    <path d="M26 -6 C 58 -10, 62 -46, 44 -60" stroke={cor} strokeWidth={9} strokeLinecap="round" fill="none" />
    <circle cx={-8} cy={-76} r={3.2} fill={FUNDO} />
    <circle cx={8} cy={-76} r={3.2} fill={FUNDO} />
  </g>
);

export const Gato3: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const ev = evolvePath(easeInOut(t / 0.6), SKYLINE);
  const s0 = marcos.pulos ?? 0.2;
  const DUR = 0.36;
  const PASSO = 0.42;
  let gx = POUSOS3[0][0];
  let gy = POUSOS3[0][1];
  let squash = 1;
  for (let k = 0; k < 3; k++) {
    const ini = s0 + k * PASSO;
    if (t >= ini) {
      const p = clamp((t - ini) / DUR);
      const [x0, y0] = POUSOS3[k];
      const [x1, y1] = POUSOS3[k + 1];
      const pe = easeInOut(p);
      gx = x0 + (x1 - x0) * pe;
      gy = y0 + (y1 - y0) * pe - Math.sin(Math.PI * pe) * 140;
      const d = t - ini - DUR;
      if (d >= 0 && d < 0.1) squash = 0.82 + 0.18 * (d / 0.1);
    }
  }
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform="translate(0 80)">
        <path
          d={SKYLINE}
          fill="none"
          stroke={PAPEL}
          strokeWidth={5}
          strokeLinejoin="round"
          strokeDasharray={ev.strokeDasharray}
          strokeDashoffset={ev.strokeDashoffset}
        />
        {POUSOS3.slice(1).map(([x, y], i) => {
          const e = pop((t - (s0 + i * PASSO + DUR)) / 0.25);
          if (e <= 0) return null;
          return (
            <g key={i} transform={`translate(${x + (i === 1 ? 70 : 0)} ${y - (i === 1 ? 60 : 130)}) scale(${e})`}>
              <circle r={30} fill={AMBAR} />
              <text y={13} textAnchor="middle" style={{ font: `400 40px ${TITULO}` }} fill={FUNDO}>
                {i + 1}
              </text>
            </g>
          );
        })}
        <g transform={`translate(${gx} ${gy}) scale(${1 / squash} ${squash})`}>
          <GatoSentado cor={AMBAR} />
        </g>
        </g>
      </svg>
      <Rotulos t={t} x={60} y={60} w={960} linhas={linhas} alinhar="center" />
    </div>
  );
};

// ---------------------------------------------------------------- relógio
/** Relógio de traço: mostra a hora de "de" e, no marco "volta", os ponteiros andam até a hora de "para". */
export const Relogio: React.FC<{
  t: number;
  marcos: Record<string, number>;
  fundo?: string;
  linhas: Linha[];
  de: [number, number];
  para?: [number, number];
  cx?: number;
  /** sem a hora escrita no mostrador (quando a fala não diz a hora, ex.: "45 minutos antes") */
  semHora?: boolean;
}> = ({ t, marcos, fundo, linhas, de, para, cx = 290, semHora = false }) => {
  const e = pop((t - 0.03) / 0.35);
  const v = para ? easeInOut((t - (marcos.volta ?? 99)) / 0.6) : 0;
  const min0 = de[0] * 60 + de[1];
  const min1 = para ? para[0] * 60 + para[1] : min0;
  const m = min0 + (min1 - min0) * v;
  const angM = (m % 60) * 6;
  const angH = ((m / 60) % 12) * 30;
  const hh = Math.floor(m / 60);
  const mm = Math.round(m % 60);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${cx} 470) scale(${e})`}>
          <circle r={200} fill="rgba(20,18,15,0.55)" stroke={PAPEL} strokeWidth={10} />
          {Array.from({ length: 12 }).map((_, i) => (
            <line key={i} x1={0} y1={-170} x2={0} y2={i % 3 === 0 ? -138 : -152} stroke={PAPEL} strokeWidth={i % 3 === 0 ? 9 : 5} transform={`rotate(${i * 30})`} />
          ))}
          <line x1={0} y1={18} x2={0} y2={-100} stroke={PAPEL} strokeWidth={14} strokeLinecap="round" transform={`rotate(${angH})`} />
          <line x1={0} y1={24} x2={0} y2={-150} stroke={AMBAR} strokeWidth={9} strokeLinecap="round" transform={`rotate(${angM})`} />
          <circle r={14} fill={AMBAR} />
          {!semHora && (
            <text y={92} textAnchor="middle" style={{ font: `400 64px ${TITULO}` }} fill={PAPEL}>
              {`${hh}:${String(mm).padStart(2, "0")}`}
            </text>
          )}
        </g>
      </svg>
      <Rotulos t={t} x={cx + 250} y={300} w={1080 - cx - 290} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- mapa do centro de Florença
/** Projeção simples (lat, lon) → tela da metade de cima (1 km ≈ 330 px). Desenho esquemático, não é mapa oficial. */
const proj = (lat: number, lon: number): [number, number] => [
  Math.round(230 + (lon - 11.2445) * 80.5 * 330),
  Math.round(110 + (43.7808 - lat) * 111.2 * 330),
];
const pts = (l: [number, number][]) => l.map(([a, b]) => proj(a, b));
const caminho = (p: [number, number][], fecha = false) =>
  p.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(" ") + (fecha ? " Z" : "");
const ARNO = pts([
  [43.7752, 11.232],
  [43.7718, 11.2425],
  [43.7697, 11.249],
  [43.7682, 11.2531],
  [43.7673, 11.2575],
  [43.7661, 11.2625],
  [43.7648, 11.2712],
]);
const CENTRO = pts([
  [43.7796, 11.2468],
  [43.7808, 11.2552],
  [43.7782, 11.2622],
  [43.7728, 11.2668],
  [43.7676, 11.2625],
  [43.7671, 11.2575],
  [43.7682, 11.2531],
  [43.7697, 11.249],
  [43.7731, 11.2452],
]);
export const LUGARES: Record<string, { p: [number, number]; nome: string }> = {
  estacao: { p: proj(43.7764, 11.248), nome: "ESTAÇÃO" },
  duomo: { p: proj(43.7731, 11.256), nome: "DUOMO" },
  ponte: { p: proj(43.768, 11.2531), nome: "PONTE VECCHIO" },
  piazzale: { p: proj(43.7629, 11.265), nome: "PIAZZALE" },
};

const Pino: React.FC<{ x: number; y: number; e: number; cor: string; nome?: string; pulso?: number }> = ({ x, y, e, cor, nome, pulso = 0 }) => (
  <g transform={`translate(${x} ${y})`}>
    {pulso > 0 && <circle r={30 + 50 * pulso} fill="none" stroke={cor} strokeWidth={5} opacity={1 - pulso} />}
    <g transform={`scale(${e})`}>
      <path d="M0 0 C -10 -18, -26 -30, -26 -48 A 26 26 0 1 1 26 -48 C 26 -30, 10 -18, 0 0 Z" fill={cor} stroke={FUNDO} strokeWidth={3} />
      <circle cy={-48} r={9} fill={FUNDO} />
    </g>
    {nome && e > 0.5 && (
      <text x={34} y={-38} style={{ font: `800 30px ${TEXTO}`, letterSpacing: "0.08em" }} fill={PAPEL} stroke={FUNDO} strokeWidth={6} paintOrder="stroke">
        {nome}
      </text>
    )}
  </g>
);

/**
 * "Fica nessa parte daqui que eu estou marcando na tela": o rio Arno e os pinos entram; no marco "marca" a região do
 * centro histórico é contornada e pintada de âmbar; no marco "print" a tela pisca como captura; no marco "estacao"
 * o pino da estação pulsa e só a rota estação → centro acende.
 */
export const Mapa: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[]; pinos?: string[] }> = ({
  t,
  marcos,
  fundo,
  linhas,
  pinos = ["estacao", "duomo", "ponte", "piazzale"],
}) => {
  const rio = evolvePath(easeInOut(t / 0.7), caminho(ARNO));
  const mk = marcos.marca ?? 99;
  const contorno = evolvePath(easeInOut((t - mk) / 0.8), caminho(CENTRO, true));
  const pinta = ease((t - mk - 0.6) / 0.5);
  const flash = marcos.print !== undefined ? clamp(1 - (t - marcos.print) / 0.25) * (t >= marcos.print ? 1 : 0) : 0;
  const me = marcos.estacao ?? 99;
  const pulso = t >= me ? ((t - me) % 0.9) / 0.9 : 0;
  const [ex, ey] = LUGARES.estacao.p;
  const [dx, dy] = LUGARES.duomo.p;
  const rota = evolvePath(easeInOut((t - me) / 0.6), `M${ex} ${ey - 10} Q ${(ex + dx) / 2} ${ey - 60} ${dx - 30} ${dy}`);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} opacidade={0.42} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <path d={caminho(CENTRO, true)} fill={`rgba(224,174,92,${0.28 * pinta})`} stroke="none" />
        <path
          d={caminho(ARNO)}
          fill="none"
          stroke="#7FB2D6"
          strokeWidth={34}
          strokeLinecap="round"
          strokeLinejoin="round"
          opacity={0.85}
          strokeDasharray={rio.strokeDasharray}
          strokeDashoffset={rio.strokeDashoffset}
        />
        <path
          d={caminho(CENTRO, true)}
          fill="none"
          stroke={AMBAR}
          strokeWidth={9}
          strokeLinejoin="round"
          strokeDasharray={contorno.strokeDasharray}
          strokeDashoffset={contorno.strokeDashoffset}
        />
        {pinta > 0 && (
          <text
            x={proj(43.7712, 11.2608)[0]}
            y={proj(43.7712, 11.2608)[1]}
            textAnchor="middle"
            style={{ font: `400 ${Math.round(64 * pinta)}px ${TITULO}` }}
            fill={AMBAR}
            stroke={FUNDO}
            strokeWidth={8}
            paintOrder="stroke"
            opacity={pinta}
          >
            FIQUE AQUI
          </text>
        )}
        {t >= me && (
          <path d={`M${ex} ${ey - 10} Q ${(ex + dx) / 2} ${ey - 60} ${dx - 30} ${dy}`} fill="none" stroke={PAPEL} strokeWidth={7} strokeDasharray={rota.strokeDasharray} strokeDashoffset={rota.strokeDashoffset} strokeLinecap="round" />
        )}
        {pinos.map((k, i) => {
          const L = LUGARES[k];
          const e = pop((t - 0.35 - i * 0.12) / 0.3);
          return <Pino key={k} x={L.p[0]} y={L.p[1]} e={e} cor={k === "estacao" && t >= me ? PALETA.vermelho : AMBAR} nome={L.nome} pulso={k === "estacao" ? pulso : 0} />;
        })}
      </svg>
      <Rotulos t={t} x={60} y={640} w={960} linhas={linhas} alinhar="center" />
      {flash > 0 && <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: flash * 0.85 }} />}
    </div>
  );
};

// ---------------------------------------------------------------- sem transporte
/** "Lá você não precisa gastar com transporte": ônibus em traço que um X vermelho risca na palavra "transporte". */
export const Transporte: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const e = pop((t - 0.03) / 0.35);
  const x = easeInOut((t - (marcos.xis ?? 0.6)) / 0.3);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(300 480) scale(${e})`}>
          <rect x={-200} y={-140} width={400} height={250} rx={34} fill="rgba(20,18,15,0.55)" stroke={PAPEL} strokeWidth={10} />
          <rect x={-170} y={-110} width={150} height={100} rx={12} fill="none" stroke={PAPEL} strokeWidth={7} />
          <rect x={20} y={-110} width={150} height={100} rx={12} fill="none" stroke={PAPEL} strokeWidth={7} />
          <line x1={-200} y1={30} x2={200} y2={30} stroke={PAPEL} strokeWidth={7} />
          <circle cx={-120} cy={115} r={34} fill={FUNDO} stroke={PAPEL} strokeWidth={9} />
          <circle cx={120} cy={115} r={34} fill={FUNDO} stroke={PAPEL} strokeWidth={9} />
          {x > 0 && (
            <>
              <line x1={-230} y1={-180} x2={-230 + 460 * x} y2={-180 + 360 * x} stroke={PALETA.vermelho} strokeWidth={26} strokeLinecap="round" />
              {x > 0.5 && <line x1={230} y1={-180} x2={230 - 460 * (x - 0.5) * 2} y2={-180 + 360 * (x - 0.5) * 2} stroke={PALETA.vermelho} strokeWidth={26} strokeLinecap="round" />}
            </>
          )}
        </g>
      </svg>
      <Rotulos t={t} x={560} y={330} w={480} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- dica extra (chave de ouro)
export const DicaOuro: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const md = marcos.dica ?? 0.3;
  const e = pop((t - 0.03) / 0.35);
  const brilho = clamp((t - md) / 0.6);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(290 560) scale(${e}) rotate(${(1 - clamp((t - 0.03) / 0.4)) * -25})`}>
          <path d="M-70 -40 L-120 170 L-60 140 L-30 200 L10 -10 Z" fill={PALETA.vermelho} stroke={PAPEL} strokeWidth={4} />
          <path d="M70 -40 L120 170 L60 140 L30 200 L-10 -10 Z" fill={PALETA.vermelho} stroke={PAPEL} strokeWidth={4} />
          <circle r={150} fill="#d4a24c" stroke="#f3d38a" strokeWidth={10} />
          <circle r={112} fill="none" stroke="#9a6d27" strokeWidth={6} />
          {/* chave no centro da medalha ("fechar com chave de ouro") */}
          <g fill="#f6dc9a">
            <circle cx={-40} cy={0} r={40} />
            <circle cx={-40} cy={0} r={16} fill="#d4a24c" />
            <rect x={-4} y={-11} width={96} height={22} rx={6} />
            <rect x={56} y={8} width={14} height={30} rx={3} />
            <rect x={78} y={8} width={14} height={22} rx={3} />
          </g>
          <path d={`M${-150 + 300 * brilho} -150 L${-110 + 300 * brilho} -150 L${-260 + 300 * brilho} 150 L${-300 + 300 * brilho} 150 Z`} fill="#fff" opacity={0.35 * (1 - brilho)} />
        </g>
      </svg>
      <Rotulos t={t} x={500} y={360} w={540} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- Mercado Central (desenho)
/** Barraca de traço com garrafas e taças (não há imagem do mercado no acervo; o desenho não se passa por foto). */
export const Mercado: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const e = ease((t - 0.03) / 0.4);
  const mg = Math.min(marcos.garrafas ?? 0.6, 0.35);
  const garrafas = [-150, -90, -30, 30, 90, 150];
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(300 300)`} opacity={e}>
          {/* toldo listrado */}
          {Array.from({ length: 6 }).map((_, i) => (
            <path key={i} d={`M${-240 + i * 80} 0 L${-160 + i * 80} 0 L${-160 + i * 80} 70 Q ${-200 + i * 80} 100 ${-240 + i * 80} 70 Z`} fill={i % 2 ? PAPEL : PALETA.vermelho} stroke={FUNDO} strokeWidth={3} />
          ))}
          <line x1={-230} y1={80} x2={-230} y2={470} stroke={PAPEL} strokeWidth={9} />
          <line x1={230} y1={80} x2={230} y2={470} stroke={PAPEL} strokeWidth={9} />
          <rect x={-260} y={380} width={520} height={90} rx={10} fill="rgba(20,18,15,0.6)" stroke={PAPEL} strokeWidth={8} />
          <line x1={-210} y1={260} x2={210} y2={260} stroke={PAPEL} strokeWidth={7} />
          {garrafas.map((x, i) => {
            const p = pouso((t - mg - i * 0.07) / 0.35);
            if (p <= 0) return null;
            return (
              <g key={i} transform={`translate(${x} ${lerp(p, 0, 1, 60, 255, (v) => v)})`}>
                <path d="M-14 0 L-14 -70 Q -14 -88 -6 -96 L-6 -126 L6 -126 L6 -96 Q 14 -88 14 -70 L14 0 Z" fill={i % 2 ? "#5b1a22" : "#3d1218"} stroke={PAPEL} strokeWidth={4} />
                <rect x={-12} y={-56} width={24} height={26} rx={3} fill={PAPEL} />
              </g>
            );
          })}
          {[-120, 0, 120].map((x, i) => {
            const p = pop((t - mg - 0.5 - i * 0.08) / 0.3);
            if (p <= 0) return null;
            return (
              <g key={i} transform={`translate(${x} 372) scale(${p})`}>
                <path d="M-26 -90 Q -26 -40 0 -36 Q 26 -40 26 -90 Z" fill="rgba(120,20,30,0.85)" stroke={PAPEL} strokeWidth={4} />
                <line x1={0} y1={-36} x2={0} y2={0} stroke={PAPEL} strokeWidth={5} />
                <line x1={-18} y1={0} x2={18} y2={0} stroke={PAPEL} strokeWidth={5} />
              </g>
            );
          })}
        </g>
      </svg>
      <Rotulos t={t} x={590} y={330} w={460} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- mapa real (print do Google Maps do Diego)
/**
 * Pedido do Diego (02/12/2026): o print do Google Maps que ele mandou, com o centro circulado (no lugar do mapa
 * desenhado). O print foi só recortado (sem a barra de busca, os botões e o painel do app); o crédito do Google Maps
 * fica no canto, porque o logo do app sai no recorte. No marco "marca" um círculo âmbar feito à mão contorna o centro
 * histórico (Duomo, Repubblica, Quartiere 1, Ponte Vecchio); "FIQUE AQUI" entra quando o círculo fecha; no marco
 * "print" a tela pisca como captura; no marco "estacao" o pino da estação (fim dos trilhos) pulsa e a rota até o
 * Duomo se desenha. Coordenadas em px do recorte de 1080 × 900.
 */
type GeoMapa = { h: number; circ: { cx: number; cy: number; rx: number; ry: number; giro: number }; estacao: [number, number]; duomo: [number, number]; fique: [number, number]; credito: boolean };
/** Tela dividida: recorte (0, 1000)–(1010, 1842) do print, escala 1,069. */
const GEO_SPLIT: GeoMapa = { h: 900, circ: { cx: 600, cy: 468, rx: 412, ry: 292, giro: -6 }, estacao: [222, 96], duomo: [650, 300], fique: [620, 612], credito: true };
/** Tela cheia: recorte (0, 495)–(940, 2166) do print, escala 1,149 (o logo do Google Maps fica no rodapé). */
const GEO_CHEIA: GeoMapa = { h: 1920, circ: { cx: 645, cy: 1083, rx: 425, ry: 314, giro: -6 }, estacao: [238, 683], duomo: [698, 903], fique: [666, 1236], credito: false };
const circuloAMao = (c: GeoMapa["circ"]) => {
  const n = 96;
  const pts: string[] = [];
  for (let k = 0; k <= n; k++) {
    const a = -1.9 + (k / n) * Math.PI * 2 * 1.07; // passa um pouco do ponto inicial, como quem circula à mão
    const r = 1 + 0.025 * Math.sin(3 * a + 0.6) + 0.012 * Math.sin(7 * a);
    const x = c.rx * r * Math.cos(a);
    const y = c.ry * r * Math.sin(a);
    const g = (c.giro * Math.PI) / 180;
    pts.push(`${k ? "L" : "M"}${(c.cx + x * Math.cos(g) - y * Math.sin(g)).toFixed(1)} ${(c.cy + x * Math.sin(g) + y * Math.cos(g)).toFixed(1)}`);
  }
  return pts.join(" ");
};
const CIRCULOS = { split: circuloAMao(GEO_SPLIT.circ), cheia: circuloAMao(GEO_CHEIA.circ) };

export const MapaReal: React.FC<{ t: number; marcos: Record<string, number>; src: string; estacao?: boolean; cheia?: boolean }> = ({ t, marcos, src, estacao = false, cheia = false }) => {
  const G = cheia ? GEO_CHEIA : GEO_SPLIT;
  const CIRCULO = cheia ? CIRCULOS.cheia : CIRCULOS.split;
  const mk = marcos.marca ?? 99;
  const ev = evolvePath(easeInOut((t - mk) / 0.9), CIRCULO);
  const fecha = ease((t - mk - 0.85) / 0.35);
  const flash = marcos.print !== undefined && t >= marcos.print ? clamp(1 - (t - marcos.print) / 0.25) : 0;
  const me = marcos.estacao ?? 99;
  const pulso = t >= me ? ((t - me) % 0.9) / 0.9 : 0;
  const [ex, ey] = G.estacao;
  const [dx, dy] = G.duomo;
  const rotaD = `M${ex} ${ey + 6} Q ${ex + 120} ${dy + 40} ${dx - 40} ${dy + 20}`;
  const rota = evolvePath(easeInOut((t - me) / 0.6), rotaD);
  const ePino = pop((t - (estacao ? 0.1 : 99)) / 0.3);
  return (
    <div style={{ position: "absolute", inset: 0, background: "#F2F2F2" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: 0, width: 1080, height: G.h, scale: String(1.0 + 0.02 * clamp(t / 5)) }} />
      <svg width={1080} height={G.h} style={{ position: "absolute", inset: 0 }}>
        <path d={CIRCULO} fill={`rgba(224,174,92,${0.16 * fecha})`} stroke="none" />
        <path
          d={CIRCULO}
          fill="none"
          stroke={AMBAR}
          strokeWidth={12}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={ev.strokeDasharray}
          strokeDashoffset={ev.strokeDashoffset}
          style={{ filter: "drop-shadow(0 3px 4px rgba(0,0,0,0.35))" }}
        />
        {fecha > 0 && (
          <text
            x={G.fique[0]}
            y={G.fique[1]}
            textAnchor="middle"
            style={{ font: `400 ${Math.round((cheia ? 104 : 88) * (0.85 + 0.15 * fecha))}px ${TITULO}` }}
            fill={AMBAR}
            stroke={FUNDO}
            strokeWidth={10}
            paintOrder="stroke"
            opacity={fecha}
          >
            FIQUE AQUI
          </text>
        )}
        {estacao && t >= me && (
          <path d={rotaD} fill="none" stroke={PALETA.vermelho} strokeWidth={8} strokeDasharray={rota.strokeDasharray} strokeDashoffset={rota.strokeDashoffset} strokeLinecap="round" />
        )}
        {estacao && (
          <Pino x={ex} y={ey} e={ePino} cor={t >= me ? PALETA.vermelho : AMBAR} nome="ESTAÇÃO" pulso={pulso} />
        )}
      </svg>
      {G.credito && (
        <div style={{ position: "absolute", right: 20, top: 14, font: `700 22px ${TEXTO}`, color: "#3C4043", textShadow: "0 0 4px #fff, 0 0 2px #fff" }}>
          Google Maps
        </div>
      )}
      {flash > 0 && <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: flash * 0.85 }} />}
    </div>
  );
};
