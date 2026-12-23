/**
 * Animações do Reel "Amsterdã não quer você lá" (reels/amsterdam-nao-te-quer/), na linguagem dos Reels de Florença e Roma,
 * Animação sempre sobre uma imagem de Amsterdam em opacidade (pedido do Diego, 01/12/2026).
 * Tudo aqui é desenho chapado, exceto o print da notícia (página real, só recortada). Só se escreve o que a fala diz.
 */
import React from "react";
import { evolvePath } from "@remotion/paths";
import { Img, staticFile } from "remotion";
import { PALETA, SOMBRA_TEXTO, TEXTO, TITULO, clamp, corDe, ease, easeInOut, folgaAcento, lerp } from "./estilo";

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
 * Fundo das animações: uma imagem de Amsterdam (quadro do acervo do Diego) em opacidade sobre a base escura,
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

export type Linha = { texto: string; em: number; ate?: number; tam?: number; cor?: string; fonte?: "titulo" | "texto" };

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
      const tam = l.tam ?? 96;
      return (
        <div key={i} style={{ overflow: "hidden", padding: "14px 12px 6px", margin: `${folgaAcento(l.texto, tam, i) - 14}px -12px 0` }}>
          <div
            style={{
              font: l.fonte === "texto" ? `800 ${tam}px ${TEXTO}` : `400 ${tam}px ${TITULO}`,
              lineHeight: 1.08,
              whiteSpace: "nowrap",
              color: corDe(l.cor),
              translate: `0 ${(1 - e) * 110}%`,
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
/** Print real (Daily Dutch News) cai na metade de cima, quica e assenta; marca-texto amarelo nas palavras ditas. */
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
                background: "rgba(224,174,92,0.30)",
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


// ---------------------------------------------------------------- três pulos do gato (casas do canal em traço)
/** Casas de canal de Amsterdam em traço: empena em degraus, empena em sino e empena em pescoço, sobre a água. */
const CASAS =
  "M0 860 L110 860 " +
  "L110 700 L140 700 L140 670 L170 670 L170 640 L250 640 L250 670 L280 670 L280 700 L310 700 L310 860 " +
  "L420 860 L420 680 C 470 680, 460 610, 500 600 L580 600 C 620 610, 610 680, 660 680 L660 860 " +
  "L770 860 L770 640 L800 640 C 830 640, 830 600, 830 560 L930 560 C 930 600, 930 640, 960 640 L990 640 L990 860 L1080 860";
const JANELAS: [number, number][] = [
  [145, 730], [195, 730], [245, 730],
  [465, 715], [525, 715], [585, 715],
  [815, 680], [865, 680], [915, 680],
  [145, 795], [245, 795], [465, 790], [585, 790], [815, 760], [865, 760], [915, 760],
];
const POUSOS3: [number, number][] = [
  [50, 856],
  [210, 636],
  [540, 596],
  [880, 556],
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
  const ev = evolvePath(easeInOut(t / 0.6), CASAS);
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
      gy = y0 + (y1 - y0) * pe - Math.sin(Math.PI * pe) * 90;
      const d = t - ini - DUR;
      if (d >= 0 && d < 0.1) squash = 0.82 + 0.18 * (d / 0.1);
    }
  }
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g>
        {JANELAS.map(([x, y], i) => (
          <rect key={i} x={x} y={y} width={32} height={44} rx={3} fill="rgba(224,174,92,0.20)" stroke={PAPEL} strokeWidth={3} opacity={clamp((t - 0.35 - i * 0.02) / 0.3) * 0.85} />
        ))}
        <path
          d={CASAS}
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
            <g key={i} transform={`translate(${x + 78} ${y - 40}) scale(${e})`}>
              <circle r={30} fill={AMBAR} />
              <text y={14} textAnchor="middle" style={{ font: `400 40px ${TITULO}` }} fill={FUNDO}>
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
      <Rotulos t={t} x={104} y={282} w={872} linhas={linhas} alinhar="center" />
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
}> = ({ t, marcos, fundo, linhas, de, para, cx = 280, semHora = false }) => {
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
        <g transform={`translate(${cx} 520) scale(${e})`}>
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
      <Rotulos t={t} x={cx + 236} y={330} w={944 - cx - 236} linhas={linhas} />
    </div>
  );
};


// ---------------------------------------------------------------- calendário das terças
/**
 * "Toda terça abre a venda pra visita pra 6 semanas depois": 7 linhas de semana; a terça de cima é a venda (vermelha) e, no
 * marco "semanas", as terças seguintes acendem uma a uma até a 6ª, a da visita.
 */
export const Semanas: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const e = ease((t - 0.03) / 0.3); // sem passar do tamanho: não encosta no texto ao lado
  const m0 = marcos.semanas ?? 0.8;
  const cel = 58;
  const TER = 1; // 2ª coluna (a semana começa na segunda)
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(90 370) scale(${e})`}>
          <rect x={-16} y={-84} width={7 * cel + 26} height={7 * cel + 100} rx={20} fill="rgba(20,18,15,0.72)" stroke={PAPEL} strokeWidth={6} />
          <path d={`M-16 -20 L-16 -64 A 20 20 0 0 1 4 -84 L${7 * cel - 10} -84 A 20 20 0 0 1 ${7 * cel + 10} -64 L${7 * cel + 10} -20 Z`} fill={PALETA.vermelho} />
          {["S", "T", "Q", "Q", "S", "S", "D"].map((d, i) => (
            <text key={i} x={i * cel + 24} y={-38} textAnchor="middle" style={{ font: `400 32px ${TITULO}` }} fill={i === TER ? AMBAR : PAPEL}>
              {d}
            </text>
          ))}
          {Array.from({ length: 49 }).map((_, i) => {
            const r = Math.floor(i / 7);
            const c = i % 7;
            const venda = c === TER && r === 0;
            const k = c === TER && r > 0 ? pop((t - m0 - (r - 1) * 0.13) / 0.22) : 0;
            const x = c * cel;
            const y = r * cel;
            return (
              <g key={i}>
                <rect x={x} y={y} width={cel - 10} height={cel - 10} rx={8} fill={venda ? PALETA.vermelho : "rgba(236,229,216,0.16)"} stroke={venda ? PAPEL : "none"} strokeWidth={3} />
                {k > 0 && (
                  <g transform={`translate(${x + 24} ${y + 24}) scale(${k})`}>
                    <rect x={-24} y={-24} width={48} height={48} rx={8} fill={AMBAR} />
                    <text y={11} textAnchor="middle" style={{ font: `400 32px ${TITULO}` }} fill={FUNDO}>
                      {r}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </g>
      </svg>
      <Rotulos t={t} x={540} y={284} w={404} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- três canais iguais
/** "Um bocado de canal igual": três canais do acervo (quadros parados) trocando em corte seco. */
export const CanalIgual: React.FC<{ t: number; fotos: string[]; tempos: number[]; linhas: Linha[] }> = ({ t, fotos, tempos, linhas }) => {
  let k = 0;
  tempos.forEach((x, i) => {
    if (t >= x) k = i;
  });
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      {fotos.map((f, i) => (
        <Img key={f} src={staticFile(f)} style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 900, objectFit: "cover", opacity: i === k ? 1 : 0 }} />
      ))}
      <Rotulos t={t} x={72} y={300} w={872} linhas={linhas} />
    </div>
  );
};

// ---------------------------------------------------------------- o ingresso que faltou
/** "Precisava ter comprado o ingresso": um ingresso só de contorno tracejado (o que você não tem) e um X que risca por cima. */
export const Ingresso: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const e = ease((t - 0.03) / 0.3); // sem passar do tamanho: não encosta no texto ao lado
  const x1 = easeInOut((t - (marcos.xis ?? 1)) / 0.14);
  const x2 = easeInOut((t - (marcos.xis ?? 1) - 0.12) / 0.14);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(540 722) rotate(-4) scale(${e})`}>
          <path
            d="M-300 -115 L300 -115 L300 -36 A 36 36 0 0 0 300 36 L300 115 L-300 115 L-300 36 A 36 36 0 0 0 -300 -36 Z"
            fill="rgba(20,18,15,0.62)"
            stroke={PAPEL}
            strokeWidth={8}
            strokeDasharray="26 18"
            strokeLinejoin="round"
          />
          <line x1={150} y1={-100} x2={150} y2={100} stroke={PAPEL} strokeWidth={6} strokeDasharray="12 14" />
          <text x={-75} y={24} textAnchor="middle" style={{ font: `400 68px ${TITULO}` }} fill={PAPEL}>
            INGRESSO
          </text>
          {/* o X fica no canhoto, à direita, para não riscar a palavra */}
          <g transform="translate(225 0)">
            {x1 > 0 && <line x1={-42} y1={-52} x2={-42 + 84 * x1} y2={-52 + 104 * x1} stroke={PALETA.vermelho} strokeWidth={22} strokeLinecap="round" />}
            {x2 > 0 && <line x1={42} y1={-52} x2={42 - 84 * x2} y2={-52 + 104 * x2} stroke={PALETA.vermelho} strokeWidth={22} strokeLinecap="round" />}
          </g>
        </g>
      </svg>
      <Rotulos t={t} x={104} y={290} w={872} linhas={linhas} alinhar="center" />
    </div>
  );
};

// ---------------------------------------------------------------- termômetro e vento
/** "11 graus com sensação de 3 por causa do vento": rajadas de traço passam e o termômetro desce de 11 para 3. */
export const Termometro: React.FC<{ t: number; marcos: Record<string, number>; fundo?: string; linhas: Linha[] }> = ({ t, marcos, fundo, linhas }) => {
  const e = pop((t - (marcos.termo ?? 0.1)) / 0.35);
  const cai = easeInOut((t - (marcos.cai ?? 2)) / 0.55);
  const g = 11 - 8 * cai;
  const frio = cai > 0.5;
  const yG = (v: number) => 170 - v * 26; // 0° em y 170, 15° em y -220
  const cor = frio ? PALETA.gelo : AMBAR;
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <FundoImg src={fundo} t={t} />
      <svg width={1080} height={900} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 7 }).map((_, i) => {
          const per = 1.15 + (i % 3) * 0.22;
          const p = ((t + i * 0.37) % per) / per;
          const x = -520 + p * 1900;
          const y = 330 + i * 78;
          return (
            <path
              key={i}
              d={`M${x} ${y} q 90 -26 180 0 t 180 0 q 60 -14 84 -34 a 24 24 0 1 0 -40 -18`}
              fill="none"
              stroke={PAPEL}
              strokeWidth={6}
              strokeLinecap="round"
              opacity={0.55 * Math.sin(Math.PI * p)}
            />
          );
        })}
        <g transform={`translate(210 560) scale(${e})`}>
          <path d="M-42 170 L-42 -230 A 42 42 0 0 1 42 -230 L42 170 A 78 78 0 1 1 -42 170 Z" fill="rgba(20,18,15,0.78)" stroke={PAPEL} strokeWidth={9} />
          <circle cy={235} r={54} fill={cor} />
          <rect x={-18} y={yG(g)} width={36} height={235 - yG(g)} rx={18} fill={cor} />
          {[0, 5, 10, 15].map((v) => (
            <line key={v} x1={54} x2={82} y1={yG(v)} y2={yG(v)} stroke={PAPEL} strokeWidth={7} strokeLinecap="round" />
          ))}
        </g>
      </svg>
      <Rotulos t={t} x={390} y={310} w={554} linhas={linhas} />
    </div>
  );
};
