/**
 * Animações do Reel "Roma não quer você lá" (reels/roma-nao-quer-voce/), copiadas do Reel de Florença (mesma linguagem do
 * formato tela dividida: traço papel, destaque âmbar) e adaptadas a Roma.
 * Pedido do Diego (Florença, 01/12/2026, mantido): animação nunca no fundo preto; sempre sobre uma imagem de Roma em opacidade.
 * Nada aqui se passa por foto: gato, relógio, calendário, fila e cardápio são desenho; o print do Turismo Roma é a página real,
 * só recortada. Só se escreve na tela o que a fala diz (FORMATOS_REELS 6). O DS V2 não entra aqui.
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
/** Print real (Turismo Roma) cai na metade de cima, quica e assenta; marca-texto âmbar nas palavras ditas. */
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


// ---------------------------------------------------------------- boneco de traço

const Boneco: React.FC<{ cor: string; s?: number }> = ({ cor, s = 1 }) => (
  <g transform={`scale(${s})`}>
    <circle cx={0} cy={-78} r={20} fill={cor} />
    <path d="M-26 -50 Q 0 -60 26 -50 L 30 10 L 14 10 L 10 -20 L 6 60 L -6 60 L -10 -20 L -14 10 L -30 10 Z" fill={cor} />
  </g>
);

// ---------------------------------------------------------------- três pulos do gato (Roma em traço)
/** Silhueta de Roma em traço: o Coliseu (arcos em três andares), o Panteão e a cúpula de São Pedro. */
const ARCOS = (x0: number, y: number, n: number, w: number, h: number) =>
  Array.from({ length: n })
    .map((_, i) => {
      const x = x0 + i * w;
      return `M${x + 8} ${y} L${x + 8} ${y - h + w / 2 - 8} A ${w / 2 - 8} ${w / 2 - 8} 0 0 1 ${x + w - 8} ${y - h + w / 2 - 8} L${x + w - 8} ${y}`;
    })
    .join(" ");
const SKYLINE =
  "M0 820 L60 820 " +
  // Coliseu: corpo em três andares, com o lado mais alto à direita
  "L60 820 L60 520 Q 200 470 360 470 L360 400 L380 400 L380 820 " +
  "L430 820 " +
  // Panteão: frontão e cúpula baixa
  "L430 640 L470 640 L560 580 L650 640 L690 640 L690 820 L700 820 L700 600 Q 760 520 830 600 L830 820 " +
  "L850 820 " +
  // cúpula de São Pedro (tambor, cúpula alta e lanterna)
  "L850 600 L870 600 L870 540 C 880 430, 920 370, 955 360 L955 320 L965 300 L975 320 L975 360 C 1010 370, 1050 430, 1060 540 L1060 600 L1080 600";
const ARCOS_COLISEU = ARCOS(80, 820, 7, 40, 100) + " " + ARCOS(80, 710, 7, 40, 90) + " " + ARCOS(80, 610, 7, 40, 80);
const POUSOS3: [number, number][] = [
  [30, 816],
  [370, 396],
  [560, 576],
  [965, 296],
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
        <path d={ARCOS_COLISEU} fill="none" stroke={PAPEL} strokeWidth={3} opacity={clamp((t - 0.4) / 0.4) * 0.8} />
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


// ---------------------------------------------------------------- calendário ("abre 30 / 60 dias antes")
/**
 * Calendário de traço: os dias acendem em âmbar até o número dito ("30 dias", "60 dias"), da data da visita para trás.
 * Com "carimbo" no marco, um carimbo bate por cima (ESGOTA). O número grande à direita é o da fala.
 */
export const Calendario: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[]; dias: number }> = ({
  t,
  marcos,
  fundo,
  linhas,
  dias,
}) => {
  const e = pop((t - 0.03) / 0.35);
  const m0 = marcos.dias ?? 0.4;
  const meses = dias > 31 ? 2 : 1;
  const cel = 50;
  const total = meses * 35;
  const acesos = Math.floor(clamp((t - m0) / 0.9) * dias);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${meses === 1 ? 110 : 60} ${meses === 1 ? 270 : 200}) scale(${e})`}>
          {Array.from({ length: meses }).map((_, k) => (
            <g key={k} transform={`translate(0 ${k * 350})`}>
              <rect x={-14} y={-64} width={7 * cel + 28} height={5 * cel + 84} rx={18} fill="rgba(20,18,15,0.6)" stroke={PAPEL} strokeWidth={6} />
              <rect x={-14} y={-64} width={7 * cel + 28} height={40} rx={18} fill={PALETA.vermelho} />
              <circle cx={70} cy={-64} r={10} fill={PAPEL} />
              <circle cx={7 * cel - 70} cy={-64} r={10} fill={PAPEL} />
            </g>
          ))}
          {Array.from({ length: total }).map((_, i) => {
            const k = Math.floor(i / 35);
            const j = i % 35;
            const x = (j % 7) * cel + 6;
            const y = k * 350 + Math.floor(j / 7) * cel;
            const ordem = total - 1 - i; // conta da data da visita (último quadrado) para trás
            const visita = ordem === 0;
            const aceso = ordem > 0 && ordem <= acesos;
            return (
              <rect
                key={i}
                x={x}
                y={y}
                width={cel - 12}
                height={cel - 12}
                rx={6}
                fill={visita ? PALETA.vermelho : aceso ? AMBAR : "rgba(236,229,216,0.12)"}
                stroke={visita ? PAPEL : "none"}
                strokeWidth={3}
              />
            );
          })}
        </g>
      </svg>
      <Rotulos t={t} x={meses === 1 ? 560 : 520} y={meses === 1 ? 300 : 300} w={meses === 1 ? 480 : 520} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- fila longa
/** "Filas muito longas": bonecos de traço entram um a um e formam uma fila que serpenteia até a porta da igreja (desenho). */
export const Fila: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const m0 = marcos.fila ?? 0.1;
  const pos: [number, number][] = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++) pos.push([r % 2 === 0 ? 120 + c * 105 : 855 - c * 105, 520 + r * 150]);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        {/* porta da igreja: arco de traço no início da fila */}
        <g opacity={clamp((t - 0.02) / 0.25)}>
          <path d="M30 600 L30 470 A 60 60 0 0 1 150 470 L150 600" fill="rgba(20,18,15,0.55)" stroke={PAPEL} strokeWidth={7} transform="translate(20 -40) scale(0.9)" />
        </g>
        {pos.map(([x, y], i) => {
          const e = pop((t - m0 - i * 0.045) / 0.25);
          if (e <= 0) return null;
          return (
            <g key={i} transform={`translate(${x} ${y}) scale(${e * 0.62})`}>
              <Boneco cor={i % 5 === 2 ? AMBAR : PAPEL} />
            </g>
          );
        })}
      </svg>
      <Rotulos t={t} x={60} y={90} w={960} linhas={linhas} alinhar="center" />
    </div>
  );
};

// ---------------------------------------------------------------- cardápio pega-turista
/** "Se no cardápio tiver muita foto do prato, é pega-turista": cardápio de traço com fotos desenhadas de pratos (não é foto de restaurante real). */
const PRATO_CORES = ["#E8C15A", "#C8452F", "#D9A441", "#9E3B2A", "#E3B75E", "#B74A2E"];
export const Cardapio: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const e = pouso(clamp((t - 0.03) / 0.45));
  const mf = marcos.fotos ?? 0.6;
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(290 ${lerp(e, 0, 1, -500, 470, (v) => v)}) rotate(-4)`}>
          <rect x={-210} y={-330} width={420} height={640} rx={16} fill="#F4F1EA" stroke={PALETA.preto} strokeWidth={6} />
          <rect x={-210} y={-330} width={420} height={80} rx={16} fill={PALETA.vermelho} />
          <text x={0} y={-276} textAnchor="middle" style={{ font: `400 54px ${TITULO}` }} fill="#F4F1EA">
            MENU
          </text>
          {Array.from({ length: 6 }).map((_, i) => {
            const cx = i % 2 === 0 ? -100 : 100;
            const cy = -170 + Math.floor(i / 2) * 170;
            const p = pop((t - mf - i * 0.12) / 0.25);
            return (
              <g key={i}>
                <g transform={`translate(${cx} ${cy}) scale(${p})`}>
                  <rect x={-85} y={-62} width={170} height={110} rx={8} fill="#2a2420" />
                  <ellipse cx={0} cy={-6} rx={64} ry={38} fill="#F4F1EA" />
                  <ellipse cx={0} cy={-8} rx={42} ry={24} fill={PRATO_CORES[i]} />
                </g>
                <rect x={cx - 80} y={cy + 58} width={110} height={10} rx={5} fill="rgba(11,10,9,0.35)" />
                <rect x={cx + 40} y={cy + 58} width={40} height={10} rx={5} fill="rgba(11,10,9,0.55)" />
              </g>
            );
          })}
        </g>
      </svg>
      <Rotulos t={t} x={560} y={300} w={480} linhas={linhas} />
    </div>
  );
};
