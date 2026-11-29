/**
 * Animações próprias do Reel de Roma (reels/roma-dicas/). Todas na linguagem do formato (FORMATOS_REELS.md, 5.4: fundo #14120F,
 * traço #ECE5D8, destaque âmbar), desenhadas como desenho (nunca se passam por foto) e com texto só do que o Diego fala.
 * Tempos em segundos do Reel (tS), já resolvidos nas palavras por reels/roma-dicas/scripts/reel.py props.
 */
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COR, SOMBRA_LETRA, SOMBRA_OBJETO, SOMBRA_TITULO, TEXTO, TITULO, clamp01, ease, easeBack, easeInOut, lerp } from "./estilo";

const entra = (tS: number, em: number, dur = 0.22) => clamp01((tS - em) / dur);

// ------------------------------------------------------------------ cartões de foto (Fórum e Palatino)
export type Cartao = { foto: string; rotulo: string; em: number; giro: number; x: number; y: number };

/** Foto em moldura branca com o nome embaixo, que cai na palavra e assenta (como uma foto impressa jogada na mesa). */
export const Cartoes: React.FC<{ tS: number; cartoes: Cartao[] }> = ({ tS, cartoes }) => (
  <AbsoluteFill>
    {cartoes.map((c, i) => {
      if (tS < c.em) return null;
      const p = clamp01((tS - c.em) / 0.32);
      const y = lerp(p, 0, 1, 1100, 0, easeBack);
      const giro = c.giro + (1 - easeBack(p)) * 10;
      const W = 520;
      const FOTO_H = 600;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: c.x - W / 2,
            top: c.y - (FOTO_H + 116) / 2,
            width: W,
            padding: "20px 20px 0",
            background: "#FBF8F2",
            borderRadius: 10,
            boxShadow: SOMBRA_OBJETO,
            translate: `0 ${y}px`,
            rotate: `${giro}deg`,
          }}
        >
          <Img src={staticFile(c.foto)} style={{ width: W - 40, height: FOTO_H - 40, objectFit: "cover", display: "block", borderRadius: 3 }} />
          <div style={{ height: 116, display: "flex", alignItems: "center", justifyContent: "center", font: `400 54px ${TITULO}`, color: COR.fundo, letterSpacing: 0.5 }}>
            {c.rotulo}
          </div>
        </div>
      );
    })}
  </AbsoluteFill>
);

// ------------------------------------------------------------------ mapa desenhado (Coliseu, Fórum, Palatino, Trastevere)
const LAT0 = 41.89;
const LON0 = 12.48;
/** Projeção local em metros (equirretangular; erro desprezível nesta escala). */
const m = (lat: number, lon: number): [number, number] => [(lon - LON0) * Math.cos((LAT0 * Math.PI) / 180) * 111320, (LAT0 - lat) * 110574];

const TIBRE: [number, number][] = [
  [41.903, 12.466], [41.899, 12.465], [41.8965, 12.4662], [41.894, 12.4685], [41.8922, 12.4708], [41.8912, 12.4735], [41.8906, 12.477],
  [41.8893, 12.4793], [41.8875, 12.48], [41.885, 12.479], [41.882, 12.4765], [41.8795, 12.4745], [41.876, 12.4725],
];
const RUAS: [number, number][][] = [
  [[41.8908, 12.4908], [41.8957, 12.483]], // Via dei Fori Imperiali
  [[41.8897, 12.4905], [41.8855, 12.4895]], // Via di San Gregorio
  [[41.8855, 12.4895], [41.887, 12.48]], // Via del Circo Massimo
  [[41.888, 12.4758], [41.882, 12.471]], // Viale di Trastevere
  [[41.8893, 12.4688], [41.889, 12.465], [41.8915, 12.4615]], // Via Garibaldi, subindo o Gianicolo
];
type Pino = { id: string; rotulo: string; lat: number; lon: number; dx: number; dy: number; ancora: "centro" | "esq" | "dir" };
const PINOS: Pino[] = [
  { id: "coliseu", rotulo: "COLISEU", lat: 41.8902, lon: 12.4922, dx: 0, dy: -46, ancora: "centro" },
  { id: "forum", rotulo: "FÓRUM ROMANO", lat: 41.8925, lon: 12.4853, dx: 0, dy: -46, ancora: "centro" },
  { id: "palatino", rotulo: "PALATINO", lat: 41.8894, lon: 12.4875, dx: 0, dy: 82, ancora: "centro" },
];
const TRASTEVERE = { lat: 41.8895, lon: 12.4703 };

type Camera = { cx: number; cy: number; k: number };
const CAM_TRES: Camera = { cx: 690, cy: -90, k: 0.95 };
const CAM_TRAS: Camera = { cx: -230, cy: -40, k: 0.6 };
const CX = 540;
const CY = 620;

export const Mapa: React.FC<{ tS: number; ini: number; modo: "tres" | "trastevere"; sol?: number[]; pulso?: number; pino?: number; transparente?: boolean }> = ({ tS, ini, modo, sol, pulso, pino, transparente }) => {
  const t = tS - ini;
  // câmera: no Trastevere, o mapa sai do Coliseu e atravessa o rio
  const pc = modo === "trastevere" ? easeInOut(t / 0.85) : 0;
  const cam: Camera = { cx: CAM_TRES.cx + (CAM_TRAS.cx - CAM_TRES.cx) * pc, cy: CAM_TRES.cy + (CAM_TRAS.cy - CAM_TRES.cy) * pc, k: CAM_TRES.k + (CAM_TRAS.k - CAM_TRES.k) * pc };
  const tela = ([x, y]: [number, number]): [number, number] => [CX + (x - cam.cx) * cam.k, CY + (y - cam.cy) * cam.k];
  const linha = (pts: [number, number][]) => pts.map((p, i) => `${i ? "L" : "M"}${tela(m(p[0], p[1])).map((v) => v.toFixed(1)).join(" ")}`).join(" ");
  const desenha = modo === "tres" ? ease(t / 0.45) : 1; // o mapa se desenha na 1ª entrada
  const col = tela(m(41.8902, 12.4922));
  // Coliseu: elipse real (188 × 156 m), eixo maior a ~ 70° do norte
  const elipse = { rx: 94 * cam.k, ry: 78 * cam.k };
  // Palatino e Circo Massimo (manchas de referência, sem nome)
  const pal = tela(m(41.8893, 12.4872));
  const circo = tela(m(41.8861, 12.4851));
  const forumA = tela(m(41.8922, 12.4838));
  // sobre a imagem de Roma (com véu), o traço do mapa fica mais forte para continuar legível
  const a = transparente ? { area: 0.2, linha: 0.6, rio: 0.5 } : { area: 0.1, linha: 0.3, rio: 0.24 };
  return (
    <AbsoluteFill style={{ background: transparente ? undefined : COR.fundo }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, filter: transparente ? "drop-shadow(0 2px 6px rgba(0,0,0,0.55))" : undefined }}>
        <g opacity={desenha}>
          <ellipse cx={pal[0]} cy={pal[1]} rx={210 * cam.k} ry={170 * cam.k} fill={`rgba(236,229,216,${a.area})`} />
          <ellipse cx={circo[0]} cy={circo[1]} rx={300 * cam.k} ry={60 * cam.k} transform={`rotate(-28 ${circo[0]} ${circo[1]})`} fill="none" stroke={`rgba(236,229,216,${a.linha})`} strokeWidth={4} />
          <rect x={forumA[0] - 170 * cam.k} y={forumA[1] - 60 * cam.k} width={420 * cam.k} height={130 * cam.k} rx={10} transform={`rotate(-28 ${forumA[0]} ${forumA[1]})`} fill={`rgba(236,229,216,${a.area})`} />
          {/* sobre a foto, as ruas parecem riscos soltos: ficam só no mapa sobre fundo liso */}
          {!transparente && RUAS.map((r, i) => (
            <path key={i} d={linha(r)} fill="none" stroke={`rgba(236,229,216,${a.linha})`} strokeWidth={7} strokeLinecap="round" />
          ))}
        </g>
        <path d={linha(TIBRE)} fill="none" stroke={`rgba(236,229,216,${a.rio})`} strokeWidth={Math.max(44, 105 * cam.k)} strokeLinecap="round" strokeLinejoin="round"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - desenha} />
        <ellipse cx={col[0]} cy={col[1]} rx={elipse.rx} ry={elipse.ry} transform={`rotate(-20 ${col[0]} ${col[1]})`} fill="none" stroke={COR.traco} strokeWidth={transparente ? 7 : 5} opacity={desenha} />
      </svg>
      {sol && <Sol tS={tS} de={sol[0]} ate={sol[1]} />}
      {PINOS.map((p, i) => {
        const em = modo === "tres" ? ini + 0.12 + i * 0.22 : ini - 1;
        const [x, y] = tela(m(p.lat, p.lon));
        const e = ease(entra(tS, em, 0.2));
        const pul = pulso !== undefined && tS >= pulso ? Math.sin(Math.PI * clamp01((tS - pulso - i * 0.1) / 0.3)) : 0;
        const rotuloVisivel = modo === "tres" ? e : 1 - pc;
        return (
          <React.Fragment key={p.id}>
            <PinoPonto x={x} y={y} e={e} escala={1 + 0.35 * pul} />
            <div style={{ position: "absolute", left: x + p.dx - 300, top: y + p.dy - 34, width: 600, textAlign: "center", font: `400 54px ${TITULO}`, color: COR.branco, opacity: rotuloVisivel, textShadow: SOMBRA_LETRA }}>
              {p.rotulo}
            </div>
          </React.Fragment>
        );
      })}
      {modo === "trastevere" && pino !== undefined && (() => {
        const [x, y] = tela(m(TRASTEVERE.lat, TRASTEVERE.lon));
        const e = ease(entra(tS, pino, 0.22));
        return (
          <>
            <PinoPonto x={x} y={y} e={ease(entra(tS, ini + 0.5, 0.2))} escala={1 + 0.25 * Math.sin(Math.PI * clamp01((tS - pino) / 0.3))} />
            <div style={{ position: "absolute", left: x - 40, top: y - 190, display: "flex", alignItems: "center", gap: 18, opacity: e, translate: `0 ${(1 - e) * 20}px` }}>
              <Cama />
              <span style={{ font: `400 66px ${TITULO}`, color: COR.branco, textShadow: SOMBRA_LETRA }}>HOSPEDAGEM</span>
            </div>
          </>
        );
      })()}
    </AbsoluteFill>
  );
};

const PinoPonto: React.FC<{ x: number; y: number; e: number; escala?: number }> = ({ x, y, e, escala = 1 }) => (
  <div style={{ position: "absolute", left: x - 19, top: y - 19, width: 38, height: 38, borderRadius: 19, background: COR.ambar, border: `6px solid ${COR.branco}`, boxSizing: "border-box",
    scale: String(e * escala), boxShadow: "0 4px 14px rgba(0,0,0,0.5)" }} />
);

/** O sol cruza o céu do mapa (nasce à esquerda, se põe à direita) em "o dia inteiro". */
const Sol: React.FC<{ tS: number; de: number; ate: number }> = ({ tS, de, ate }) => {
  if (tS < de - 0.15) return null;
  const p = easeInOut((tS - de) / (ate - de));
  const ang = Math.PI * (1 - p);
  const x = 540 + 380 * Math.cos(ang);
  const y = 380 - 120 * Math.sin(ang);
  const o = clamp01((tS - de + 0.15) / 0.15) * (1 - clamp01((tS - ate) / 0.2));
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: o }}>
      <path d={`M 160 380 A 380 120 0 0 1 920 380`} fill="none" stroke="rgba(224,174,92,0.35)" strokeWidth={4} strokeDasharray="10 14" />
      <g transform={`translate(${x} ${y})`}>
        {Array.from({ length: 8 }, (_, i) => (
          <line key={i} x1={0} y1={-38} x2={0} y2={-52} stroke={COR.ambar} strokeWidth={6} strokeLinecap="round" transform={`rotate(${i * 45})`} />
        ))}
        <circle r={28} fill={COR.ambar} />
      </g>
    </svg>
  );
};

const Cama: React.FC = () => (
  <svg width={92} height={70} viewBox="0 0 92 70">
    <rect x={4} y={34} width={84} height={20} rx={4} fill={COR.ambar} />
    <rect x={4} y={10} width={10} height={56} rx={3} fill={COR.traco} />
    <rect x={78} y={44} width={10} height={22} rx={3} fill={COR.traco} />
    <rect x={18} y={20} width={24} height={14} rx={5} fill={COR.traco} />
  </svg>
);

// ------------------------------------------------------------------ ingressos em leque
const Bilhetinho: React.FC<{ cor: string }> = ({ cor }) => (
  <div style={{ width: 300, height: 500, borderRadius: 22, background: "#FBF8F2", overflow: "hidden", position: "relative",
    // picote dos dois lados de verdade (furo transparente), para funcionar sobre qualquer fundo
    maskImage: "radial-gradient(circle 16px at 0 152px, transparent 15px, black 16px), radial-gradient(circle 16px at 100% 152px, transparent 15px, black 16px)",
    maskComposite: "intersect", WebkitMaskComposite: "source-in" }}>
    <div style={{ height: 150, background: cor }} />
    <svg width={300} height={350} style={{ position: "absolute", top: 150, left: 0 }}>
      <line x1={22} y1={8} x2={278} y2={8} stroke={COR.fundo} strokeOpacity={0.35} strokeWidth={4} strokeDasharray="2 12" strokeLinecap="round" />
      {/* arcos do Coliseu, em traço */}
      {[0, 1, 2].map((r) =>
        [0, 1, 2, 3, 4].map((c) => (
          <path key={`${r}${c}`} d={`M ${50 + c * 42} ${150 + r * 52} v -22 a 15 15 0 0 1 30 0 v 22`} fill="none" stroke={COR.fundo} strokeOpacity={0.55} strokeWidth={4} />
        )),
      )}
      <line x1={40} y1={152} x2={260} y2={152} stroke={COR.fundo} strokeOpacity={0.55} strokeWidth={4} />
      <line x1={40} y1={204} x2={260} y2={204} stroke={COR.fundo} strokeOpacity={0.55} strokeWidth={4} />
      <line x1={40} y1={256} x2={260} y2={256} stroke={COR.fundo} strokeOpacity={0.55} strokeWidth={4} />
    </svg>
  </div>
);

export const Ingressos: React.FC<{ tS: number; ini: number; abre: number; transparente?: boolean }> = ({ tS, ini, abre, transparente }) => {
  const sobe = ease((tS - ini) / 0.25);
  const cores = [COR.ambar, "#C9874A", "#8E6A3E", "#5E5446"];
  const giros = [-21, -7, 7, 21];
  return (
    <AbsoluteFill style={{ background: transparente ? undefined : COR.fundo }}>
      {cores.map((c, i) => {
        const p = easeBack(clamp01((tS - abre - i * 0.05) / 0.3));
        return (
          <div key={i} style={{ position: "absolute", left: 540 - 150, top: 380, filter: "drop-shadow(0 14px 26px rgba(0,0,0,0.45))", transformOrigin: "150px 760px", rotate: `${giros[i] * p}deg`, translate: `${(i - 1.5) * 26 * p}px ${(1 - sobe) * 900}px` }}>
            <Bilhetinho cor={c} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ calendário
export const Calendario: React.FC<{ tS: number; ini: number; modo: "programar" | "dias"; marca?: number; dias?: number; numero?: string; rotulo?: string; em?: number; transparente?: boolean }> = (g) => {
  const { tS, ini } = g;
  const sobe = ease((tS - ini) / 0.25);
  const dias = g.modo === "dias";
  const cel = dias ? 50 : 74;
  const gap = dias ? 7 : 9;
  const pad = dias ? 22 : 32;
  const larg = 7 * cel + 6 * gap + 2 * pad;
  const topo = dias ? 592 : 330; // no modo dias o calendário termina acima da legenda (y 1020)
  // dias acesos: os N dias até o dia da visita (marcado com o anel)
  const visita = dias && g.dias === 30 ? 30 : 26;
  const acesos = (d: number) => {
    if (!dias || g.em === undefined) return 0;
    const ini0 = visita - (g.dias as number) + 1;
    if (d < ini0 || d > visita) return 0;
    const ordem = d - ini0;
    const passo = g.dias === 30 ? 0.018 : 0.05;
    return clamp01((tS - g.em - ordem * passo) / 0.08);
  };
  const p = g.marca !== undefined ? easeInOut((tS - g.marca) / 0.35) : 0;
  const numE = dias && g.em !== undefined ? easeBack(clamp01((tS - g.em) / 0.3)) : 0;
  return (
    <AbsoluteFill style={{ background: g.transparente ? undefined : COR.fundo }}>
      {dias && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 236, textAlign: "center", opacity: clamp01(numE * 2) }}>
          <div style={{ font: `400 270px ${TITULO}`, lineHeight: 1, color: COR.ambar, scale: String(0.7 + 0.3 * numE), textShadow: SOMBRA_TITULO }}>{g.numero}</div>
          <div style={{ font: `800 44px ${TEXTO}`, color: COR.branco, marginTop: 8, letterSpacing: 1, textShadow: SOMBRA_LETRA }}>{g.rotulo}</div>
        </div>
      )}
      <div style={{ position: "absolute", left: 540 - larg / 2, top: topo, width: larg, borderRadius: 26, background: "#FBF8F2", boxShadow: SOMBRA_OBJETO, overflow: "hidden", translate: `0 ${(1 - sobe) * 1000}px` }}>
        <div style={{ height: dias ? 50 : 92, background: COR.ambar, position: "relative" }}>
          {[0.28, 0.72].map((f) => (
            <div key={f} style={{ position: "absolute", left: `calc(${f * 100}% - 9px)`, top: -14, width: 18, height: dias ? 36 : 56, borderRadius: 9, background: COR.fundo }} />
          ))}
        </div>
        <div style={{ padding: pad, display: "grid", gridTemplateColumns: `repeat(7, ${cel}px)`, gap }}>
          {Array.from({ length: 31 }, (_, i) => {
            const d = i + 1;
            const a = acesos(d);
            const marcado = g.modo === "programar" && d === 18;
            return (
              <div key={d} style={{ width: cel, height: cel, borderRadius: 12, position: "relative", display: "flex", alignItems: "center", justifyContent: "center",
                background: a > 0 ? `rgba(224,174,92,${a})` : "rgba(20,18,15,0.06)", font: `800 ${dias ? 22 : 30}px ${TEXTO}`, color: a > 0.5 ? COR.fundo : "rgba(20,18,15,0.55)" }}>
                {d}
                {marcado && (
                  <svg width={cel + 40} height={cel + 40} style={{ position: "absolute", left: -20, top: -20, overflow: "visible" }}>
                    <ellipse cx={(cel + 40) / 2} cy={(cel + 40) / 2} rx={cel / 2 + 14} ry={cel / 2 + 10} fill="none" stroke={COR.ambar} strokeWidth={8} strokeLinecap="round"
                      pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} transform={`rotate(-12 ${(cel + 40) / 2} ${(cel + 40) / 2})`} />
                  </svg>
                )}
                {dias && d === visita && a > 0 && <div style={{ position: "absolute", inset: -6, borderRadius: 16, border: `5px solid ${COR.fundo}` }} />}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ ingresso básico (o que ele inclui)
export const Bilhete: React.FC<{ tS: number; b: { numero: string; titulo: string; em: number; itens: [string, number][] } }> = ({ tS, b }) => {
  const e = easeBack(clamp01((tS - b.em) / 0.32));
  if (tS < b.em) return null;
  return (
    <div style={{ position: "absolute", left: 540 - 430, top: 300, width: 860, height: 560, display: "flex", borderRadius: 26, overflow: "hidden", boxShadow: SOMBRA_OBJETO,
      translate: `0 ${(1 - e) * 900}px`, rotate: `${(1 - e) * -6}deg` }}>
      <div style={{ width: 210, background: COR.fundo, display: "flex", alignItems: "center", justifyContent: "center", font: `400 220px ${TITULO}`, color: COR.ambar }}>{b.numero}</div>
      <div style={{ width: 0, borderLeft: `6px dashed rgba(20,18,15,0.35)` }} />
      <div style={{ flex: 1, background: "#FBF8F2", padding: "44px 48px" }}>
        <div style={{ font: `400 78px ${TITULO}`, color: COR.fundo, lineHeight: 1 }}>{b.titulo}</div>
        <div style={{ marginTop: 36, display: "flex", flexDirection: "column", gap: 22 }}>
          {b.itens.map(([txt, em], i) => {
            const k = ease(clamp01((tS - em) / 0.18));
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 22, opacity: k, translate: `${(1 - k) * 30}px 0` }}>
                <svg width={52} height={52} viewBox="0 0 52 52">
                  <circle cx={26} cy={26} r={26} fill={COR.ambar} />
                  <path d="M 14 27 L 23 36 L 39 18" fill="none" stroke={COR.fundo} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
                </svg>
                <span style={{ font: `800 46px ${TEXTO}`, color: COR.fundo }}>{txt}</span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ link oficial na legenda
export const Chips: React.FC<{ tS: number; chips: [string, number][] }> = ({ tS, chips }) => (
  <AbsoluteFill>
    {chips.map(([txt, em], i) => {
      if (tS < em) return null;
      const e = easeBack(clamp01((tS - em) / 0.24));
      const destaque = i === chips.length - 1;
      const seta = txt === "NA LEGENDA";
      const pulo = seta ? 10 * Math.abs(Math.sin(((tS - em) * Math.PI) / 0.45)) : 0;
      return (
        <div key={i} style={{ position: "absolute", left: 0, right: 0, top: 360 + i * 170, display: "flex", justifyContent: "center", opacity: clamp01(e * 2), scale: String(0.8 + 0.2 * e) }}>
          <div style={{ display: "flex", alignItems: "center", gap: 20, padding: "18px 40px", borderRadius: 20, background: destaque ? COR.ambar : "#FBF8F2", boxShadow: SOMBRA_OBJETO,
            font: `400 76px ${TITULO}`, color: COR.fundo }}>
            {i === 0 && (
              <svg width={64} height={64} viewBox="0 0 64 64">
                <path d="M 27 37 L 37 27" stroke={COR.fundo} strokeWidth={7} strokeLinecap="round" />
                <path d="M 30 18 l 6 -6 a 11 11 0 0 1 16 16 l -6 6" fill="none" stroke={COR.fundo} strokeWidth={7} strokeLinecap="round" />
                <path d="M 34 46 l -6 6 a 11 11 0 0 1 -16 -16 l 6 -6" fill="none" stroke={COR.fundo} strokeWidth={7} strokeLinecap="round" />
              </svg>
            )}
            {txt}
            {seta && (
              <svg width={56} height={70} viewBox="0 0 56 70" style={{ translate: `0 ${pulo}px` }}>
                <path d="M 28 6 L 28 58 M 8 40 L 28 60 L 48 40" fill="none" stroke={COR.fundo} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            )}
          </div>
        </div>
      );
    })}
  </AbsoluteFill>
);

// ------------------------------------------------------------------ etiqueta (ingresso nº + nome, ou lugar) sobre o vídeo
export type Etiqueta = { numero?: string | null; texto: string; em: number; ate: number; x: number; y: number; seta?: "baixo" | "cima" | null };

export const Etiquetas: React.FC<{ tS: number; etiquetas: Etiqueta[] }> = ({ tS, etiquetas }) => (
  <AbsoluteFill>
    {etiquetas.map((t, i) => {
      if (tS < t.em || tS >= t.ate) return null;
      const e = ease(clamp01((tS - t.em) / 0.22));
      const H = 104;
      const s = t.seta ? ease(clamp01((tS - t.em - 0.12) / 0.25)) : 0;
      return (
        <div key={i} style={{ position: "absolute", left: t.x, top: t.y, opacity: e, translate: `${(1 - e) * -60}px 0` }}>
          {t.seta === "cima" && <Seta dir="cima" p={s} />}
          <div style={{ display: "flex", height: H, borderRadius: 16, overflow: "hidden", boxShadow: SOMBRA_OBJETO }}>
            <div style={{ width: H, background: COR.fundo, display: "flex", alignItems: "center", justifyContent: "center", font: `400 66px ${TITULO}`, color: COR.ambar }}>
              {t.numero ?? (
                <svg width={46} height={60} viewBox="0 0 46 60">
                  <path d="M 23 58 C 23 58 3 34 3 21 a 20 20 0 0 1 40 0 C 43 34 23 58 23 58 Z" fill={COR.ambar} />
                  <circle cx={23} cy={21} r={8} fill={COR.fundo} />
                </svg>
              )}
            </div>
            <div style={{ background: "#FBF8F2", padding: "0 30px", display: "flex", alignItems: "center", font: `400 64px ${TITULO}`, color: COR.fundo, whiteSpace: "nowrap" }}>{t.texto}</div>
          </div>
          {t.seta === "baixo" && <Seta dir="baixo" p={s} />}
        </div>
      );
    })}
  </AbsoluteFill>
);

const Seta: React.FC<{ dir: "baixo" | "cima"; p: number }> = ({ dir, p }) => {
  const L = 150;
  return (
    <svg width={104} height={L} viewBox={`0 0 104 ${L}`} style={{ display: "block", rotate: dir === "cima" ? "180deg" : "0deg" }}>
      <path d={`M 52 8 L 52 ${L - 12} M 30 ${L - 34} L 52 ${L - 10} L 74 ${L - 34}`} fill="none" stroke={COR.ambar} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
        pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} style={{ filter: "drop-shadow(0 2px 4px rgba(0,0,0,0.6))" }} />
    </svg>
  );
};

// ------------------------------------------------------------------ título do lugar (TRASTEVERE)
export const Titulo: React.FC<{ tS: number; texto: string; em: number }> = ({ tS, texto, em }) => {
  if (tS < em) return null;
  const e = ease(clamp01((tS - em) / 0.35));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 420, textAlign: "center", font: `400 168px ${TITULO}`, color: COR.branco, opacity: e,
      letterSpacing: `${(1 - e) * 0.12}em`, textShadow: SOMBRA_TITULO }}>
      {texto}
    </div>
  );
};
