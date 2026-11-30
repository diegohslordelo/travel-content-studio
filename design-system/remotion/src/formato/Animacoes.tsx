/**
 * Animações da linguagem do formato (FORMATOS_REELS.md, 5.4): fundo #14120F, traço #ECE5D8, destaque âmbar #E0AE5C.
 * Ilustração nunca se passa por foto: tudo é traço e cor chapada.
 * Todo texto na tela sai da fala (FORMATOS_REELS.md, 6). Os tempos (beats) chegam em ms, relativos ao início da cena.
 * O conteúdo fica entre y 180 e 1180: a legenda do formato ocupa a faixa de y 1320.
 */
import React from "react";
import { AbsoluteFill, Easing } from "remotion";
import { kf, useMs } from "../ds/tempo";
import { FMT } from "./fontes";

const OUT = Easing.out(Easing.cubic);
const INOUT = Easing.inOut(Easing.cubic);
const BACK = Easing.out(Easing.back(1.6));

type Beats = Record<string, number>;

/** Quando a cena tem imagem de fundo (decisão do Diego, 30/11/2026: animação nunca em fundo preto liso),
 * o Narrado desenha a imagem com opacidade por baixo e a animação fica transparente. */
export const FundoTransparente = React.createContext(false);

const Fundo: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const transparente = React.useContext(FundoTransparente);
  return <AbsoluteFill style={{ background: transparente ? "transparent" : FMT.fundo }}>{children}</AbsoluteFill>;
};

/** Traço que se desenha (stroke-dashoffset). */
const desenho = (t: number, ini: number, dur: number, comp: number) => ({
  strokeDasharray: comp,
  strokeDashoffset: comp * (1 - kf(t, [ini, ini + dur], [0, 1], OUT)),
});

/** Carimbo "ESGOTADO": bate (escala 1,8 → 1 em 180 ms) e treme a cena. */
const Carimbo: React.FC<{ t: number; em: number; y: number; texto?: string }> = ({ t, em, y, texto = "ESGOTADO" }) => {
  if (t < em) return null;
  const e = kf(t, [em, em + 180], [1.8, 1], OUT);
  const o = kf(t, [em, em + 90], [0, 1]);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: y,
        display: "flex",
        justifyContent: "center",
        opacity: o,
      }}
    >
      <div
        style={{
          transform: `rotate(-9deg) scale(${e})`,
          border: `10px solid ${FMT.destaque}`,
          borderRadius: 18,
          padding: "6px 34px 0",
          fontFamily: "Anton",
          fontSize: 150,
          lineHeight: 1.15,
          color: FMT.destaque,
          background: "rgba(20,18,15,0.82)",
          letterSpacing: 4,
        }}
      >
        {texto}
      </div>
    </div>
  );
};

/** Tremor de 220 ms depois de um impacto. */
const tremor = (t: number, em: number | undefined): number => {
  if (em === undefined || t < em || t > em + 220) return 0;
  const d = (t - em) / 220;
  return Math.sin(d * Math.PI * 6) * 9 * (1 - d);
};

/* ------------------------------------------------------------------ */
/* Subterrâneo do Coliseu: corte com 2 andares, túneis, jaulas e 28 elevadores */

export const Subterraneo: React.FC<{ beats: Beats }> = ({ beats: b }) => {
  const t = useMs();
  const PISO = 600;
  const N1 = [650, 820];
  const N2 = [860, 1030];
  const X0 = 72;
  const X1 = 1008;
  const pocos = [150, 270, 390, 510, 630, 750, 870, 990].slice(0, 7).map((x, i) => x + (i === 6 ? -60 : 0));
  const arcos = Array.from({ length: 8 }, (_, i) => 110 + i * 116);
  const n = Math.round(kf(t, [b.n28, b.n28 + 520], [0, 28], OUT));
  const fadeArq = kf(t, [b.n28 - 100, b.n28 + 200], [1, 0.25]);
  const dy = tremor(t, b.batalha);
  return (
    <Fundo>
      <svg width={1080} height={1920} style={{ position: "absolute", transform: `translateY(${dy}px)` }}>
        {/* arquibancadas (silhueta simples do Coliseu acima do piso) */}
        <g opacity={0.45 * fadeArq} stroke={FMT.traco} strokeWidth={4} fill="none">
          <path d={`M ${X0} ${PISO} L 200 330 L 330 330`} style={desenho(t, 0, 500, 500)} />
          <path d={`M ${X1} ${PISO} L 880 330 L 750 330`} style={desenho(t, 60, 500, 500)} />
          <path d={`M 120 ${PISO - 90} L 250 420`} style={desenho(t, 120, 400, 300)} />
          <path d={`M 960 ${PISO - 90} L 830 420`} style={desenho(t, 160, 400, 300)} />
        </g>
        {/* piso da arena */}
        <line x1={X0} y1={PISO} x2={X1} y2={PISO} stroke={FMT.traco} strokeWidth={8} style={desenho(t, 0, 350, 940)} />
        {/* alçapões no piso: abrem no "batalha" */}
        {pocos.map((x, i) => {
          const a = kf(t, [b.batalha + i * 25, b.batalha + i * 25 + 160], [0, -70], OUT);
          return (
            <line
              key={`al${i}`}
              x1={x - 34}
              y1={PISO}
              x2={x + 34}
              y2={PISO}
              stroke={FMT.destaque}
              strokeWidth={10}
              opacity={t >= b.n28 ? 1 : 0}
              transform={`rotate(${a} ${x - 34} ${PISO})`}
            />
          );
        })}
        {/* os 2 andares */}
        {[N1, N2].map(([y0, y1], k) => (
          <rect
            key={`n${k}`}
            x={X0}
            y={y0}
            width={X1 - X0}
            height={y1 - y0}
            rx={10}
            fill="none"
            stroke={FMT.traco}
            strokeWidth={5}
            style={desenho(t, b.dois + k * 180, 520, 2 * (X1 - X0 + y1 - y0))}
          />
        ))}
        {/* túneis: arcos nos dois andares */}
        {[N1, N2].map(([y0, y1], k) =>
          arcos.map((x, i) => {
            const em = b.tuneis + (k * 8 + i) * 22;
            const o = kf(t, [em, em + 160], [0, 1], OUT);
            const h = y1 - y0 - 40;
            return (
              <path
                key={`a${k}-${i}`}
                d={`M ${x - 34} ${y1 - 14} L ${x - 34} ${y1 - h + 20} A 34 34 0 0 1 ${x + 34} ${y1 - h + 20} L ${x + 34} ${y1 - 14}`}
                fill="none"
                stroke={FMT.traco}
                strokeWidth={4}
                opacity={o * (t >= b.n28 ? 0.55 : 1)}
              />
            );
          }),
        )}
        {/* jaulas: grades âmbar em arcos alternados */}
        {[N1, N2].map(([y0, y1], k) =>
          arcos
            .filter((_, i) => (i + k) % 2 === 0)
            .map((x, i) => {
              const em = b.jaulas + (k * 4 + i) * 35;
              const p = kf(t, [em, em + 200], [0, 1], OUT);
              const h = y1 - y0 - 40;
              if (p <= 0.02) return null;
              return (
                <g key={`j${k}-${i}`} opacity={t >= b.n28 ? 0.55 : 1}>
                  {[-18, 0, 18].map((dx) => (
                    <line
                      key={dx}
                      x1={x + dx}
                      y1={y1 - 14}
                      x2={x + dx}
                      y2={y1 - 14 - (h - 10) * p}
                      stroke={FMT.destaque}
                      strokeWidth={6}
                      strokeLinecap="round"
                    />
                  ))}
                </g>
              );
            }),
        )}
        {/* 28 elevadores: pocos e plataformas que sobem até o piso */}
        {pocos.map((x, i) => {
          const o = kf(t, [b.n28 + i * 40, b.n28 + i * 40 + 200], [0, 1], OUT);
          const sobe = kf(t, [b.subem + i * 70, b.subem + i * 70 + 900], [0, 1], INOUT);
          const y = 990 - (990 - (PISO - 4)) * sobe;
          const pop = kf(t, [b.batalha + i * 25, b.batalha + i * 25 + 180, b.batalha + i * 25 + 320], [0, -36, -22], OUT);
          return (
            <g key={`p${i}`} opacity={o}>
              <rect x={x - 38} y={PISO} width={76} height={1032 - PISO} fill="none" stroke={FMT.traco} strokeWidth={3} strokeDasharray="10 10" />
              <rect x={x - 32} y={y - 56 + pop} width={64} height={56} rx={6} fill={FMT.destaque} />
              {[-12, 0, 12].map((dx) => (
                <line key={dx} x1={x + dx} y1={y - 50 + pop} x2={x + dx} y2={y - 6 + pop} stroke={FMT.fundo} strokeWidth={4} />
              ))}
            </g>
          );
        })}
      </svg>
      {/* número 28 */}
      {t >= b.n28 ? (
        <div
          style={{
            position: "absolute",
            top: 200,
            left: 0,
            right: 0,
            textAlign: "center",
            fontFamily: "Anton",
            color: FMT.destaque,
            fontSize: 250,
            lineHeight: 1,
            transform: `scale(${kf(t, [b.n28, b.n28 + 160, b.n28 + 300], [0.6, 1.08, 1], OUT)}) translateY(${dy}px)`,
          }}
        >
          {n}
          <div style={{ fontFamily: "Inter", fontWeight: 900, fontSize: 52, color: FMT.traco, letterSpacing: 6, marginTop: 6 }}>ELEVADORES</div>
        </div>
      ) : null}
    </Fundo>
  );
};

/* ------------------------------------------------------------------ */
/* Calendário: "30 DIAS", "7 DIAS"; carimbo opcional */

export const Calendario: React.FC<{ beats: Beats; dias: number; rotulo?: string }> = ({ beats: b, dias, rotulo }) => {
  const t = useMs();
  const ent = kf(t, [0, 220], [0, 1], OUT);
  const n = Math.max(1, Math.round(kf(t, [b.num, b.num + 420], [1, dias], OUT)));
  const giro = kf(t, [b.num, b.num + 140, b.num + 280], [0, 70, 0], OUT);
  const dx = tremor(t, b.carimbo);
  return (
    <Fundo>
      <div
        style={{
          position: "absolute",
          left: 260,
          top: 300,
          width: 560,
          height: 640,
          opacity: ent,
          transform: `translateY(${(1 - ent) * 40}px) translateX(${dx}px) scale(${0.92 + 0.08 * ent})`,
          border: `6px solid ${FMT.traco}`,
          borderRadius: 34,
          background: FMT.painel,
          overflow: "hidden",
        }}
      >
        <div style={{ height: 120, background: FMT.destaque, display: "flex", alignItems: "center", justifyContent: "center", gap: 170 }}>
          {[0, 1].map((k) => (
            <div key={k} style={{ width: 34, height: 34, borderRadius: 17, background: FMT.fundo }} />
          ))}
        </div>
        <div
          style={{
            textAlign: "center",
            fontFamily: "Anton",
            fontSize: 300,
            lineHeight: 1.1,
            color: FMT.traco,
            marginTop: 10,
            transform: `perspective(800px) rotateX(${giro}deg)`,
          }}
        >
          {t >= b.num ? n : ""}
        </div>
        <div style={{ textAlign: "center", fontFamily: "Inter", fontWeight: 900, fontSize: 76, color: FMT.destaque, letterSpacing: 8, opacity: kf(t, [b.num + 120, b.num + 300], [0, 1]) }}>
          DIAS
        </div>
      </div>
      {rotulo ? (
        <div
          style={{
            position: "absolute",
            top: 196,
            left: 0,
            right: 0,
            textAlign: "center",
            fontFamily: "Inter",
            fontWeight: 900,
            fontSize: 54,
            letterSpacing: 6,
            color: FMT.traco,
            opacity: kf(t, [60, 260], [0, 1]),
          }}
        >
          {rotulo}
        </div>
      ) : null}
      {b.carimbo !== undefined ? <Carimbo t={t} em={b.carimbo} y={620} /> : null}
    </Fundo>
  );
};

/* ------------------------------------------------------------------ */
/* Site oficial do ingresso (tela genérica, sem marca): 60 dias e esgotado */

export const SiteIngresso: React.FC<{ beats: Beats }> = ({ beats: b }) => {
  const t = useMs();
  const ent = kf(t, [0, 240], [0, 1], OUT);
  const cel = 78;
  const gap = 12;
  const x0 = 540 - (7 * cel + 6 * gap) / 2;
  const y0 = 560;
  const chip = kf(t, [b.n60, b.n60 + 260], [0, 1], BACK);
  const dx = tremor(t, b.esgotado);
  return (
    <Fundo>
      <div
        style={{
          position: "absolute",
          left: 170,
          top: 230,
          width: 740,
          height: 940,
          border: `6px solid ${FMT.traco}`,
          borderRadius: 48,
          background: FMT.painel,
          opacity: ent,
          transform: `translateY(${(1 - ent) * 60}px) translateX(${dx}px)`,
        }}
      >
        <div style={{ padding: "54px 56px 0", fontFamily: "Inter", fontWeight: 900, fontSize: 62, color: FMT.traco, letterSpacing: 2 }}>INGRESSO</div>
        <div style={{ padding: "6px 56px 0", fontFamily: "Inter", fontWeight: 800, fontSize: 36, color: FMT.destaque, letterSpacing: 3 }}>SITE OFICIAL</div>
        <div style={{ margin: "26px 56px 0", height: 4, background: FMT.traco, opacity: 0.3 }} />
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute", transform: `translateX(${dx}px)`, opacity: ent }}>
        {Array.from({ length: 35 }, (_, i) => {
          const c = i % 7;
          const r = Math.floor(i / 7);
          const x = x0 + c * (cel + gap);
          const y = y0 + r * (cel + gap);
          const o = kf(t, [80 + i * 12, 240 + i * 12], [0, 1], OUT);
          const xis = kf(t, [b.esgotado + i * 14, b.esgotado + i * 14 + 120], [0, 1], OUT);
          return (
            <g key={i} opacity={o}>
              <rect x={x} y={y} width={cel} height={cel} rx={12} fill="none" stroke={FMT.traco} strokeWidth={3} opacity={0.75} />
              <text x={x + cel / 2} y={y + cel / 2 + 13} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={34} fill={FMT.traco} opacity={0.85}>
                {(i % 31) + 1}
              </text>
              {xis > 0 ? (
                <g stroke={FMT.destaque} strokeWidth={7} strokeLinecap="round">
                  <line x1={x + 14} y1={y + 14} x2={x + 14 + (cel - 28) * xis} y2={y + 14 + (cel - 28) * xis} />
                  <line x1={x + cel - 14} y1={y + 14} x2={x + cel - 14 - (cel - 28) * xis} y2={y + 14 + (cel - 28) * xis} />
                </g>
              ) : null}
            </g>
          );
        })}
      </svg>
      {t >= b.n60 ? (
        <div
          style={{
            position: "absolute",
            top: 118,
            right: 70,
            transform: `scale(${chip}) rotate(4deg)`,
            transformOrigin: "100% 0%",
            background: FMT.destaque,
            borderRadius: 26,
            padding: "10px 30px 6px",
            textAlign: "center",
            boxShadow: "0 18px 40px rgba(0,0,0,0.5)",
          }}
        >
          <div style={{ fontFamily: "Anton", fontSize: 128, lineHeight: 1.05, color: FMT.fundo }}>60 DIAS</div>
          <div style={{ fontFamily: "Inter", fontWeight: 900, fontSize: 30, color: FMT.fundo, letterSpacing: 3, paddingBottom: 10 }}>DE ANTECEDÊNCIA</div>
        </div>
      ) : null}
      <Carimbo t={t} em={b.esgotado} y={700} />
    </Fundo>
  );
};

/* ------------------------------------------------------------------ */
/* Outras plataformas: muito caro */

export const MuitoCaro: React.FC<{ beats: Beats }> = ({ beats: b }) => {
  const t = useMs();
  const xs = [90, 420, 750];
  const dx = tremor(t, b.caro);
  return (
    <Fundo>
      {xs.map((x, i) => {
        const em = b.plataformas + i * 90;
        const e = kf(t, [em - 300, em], [0, 1], BACK);
        const sobe = kf(t, [b.muito + i * 60, b.muito + i * 60 + 360], [0, 1], BACK);
        const euros = 1 + Math.round(2 * sobe);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: 300,
              width: 240,
              height: 470,
              opacity: kf(t, [em - 300, em - 150], [0, 1]),
              transform: `translateY(${(1 - e) * -120 + dx}px)`,
              border: `5px solid ${FMT.traco}`,
              borderRadius: 30,
              background: FMT.painel,
              overflow: "hidden",
            }}
          >
            <div style={{ height: 60, background: FMT.traco, opacity: 0.18 }} />
            <div style={{ margin: "30px 30px 0", height: 18, borderRadius: 9, background: FMT.traco, opacity: 0.35 }} />
            <div style={{ margin: "16px 30px 0", width: 120, height: 18, borderRadius: 9, background: FMT.traco, opacity: 0.25 }} />
            <div
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                bottom: 40,
                textAlign: "center",
                fontFamily: "Anton",
                fontSize: 96 + 22 * sobe,
                lineHeight: 1,
                color: FMT.destaque,
                letterSpacing: 2,
              }}
            >
              {"€".repeat(euros)}
            </div>
            {/* seta subindo */}
            <svg width={240} height={470} style={{ position: "absolute", left: 0, top: 0, opacity: sobe }}>
              <path d={`M 120 ${300 - 120 * sobe} l -34 40 m 34 -40 l 34 40 m -34 -40 v 120`} stroke={FMT.destaque} strokeWidth={10} fill="none" strokeLinecap="round" />
            </svg>
          </div>
        );
      })}
      {t >= b.muito ? (
        <div
          style={{
            position: "absolute",
            top: 860,
            left: 0,
            right: 0,
            textAlign: "center",
            fontFamily: "Anton",
            fontSize: 190,
            lineHeight: 1,
            color: FMT.destaque,
            transform: `scale(${kf(t, [b.muito, b.muito + 180], [1.6, 1], OUT)}) translateX(${dx}px)`,
            opacity: kf(t, [b.muito, b.muito + 90], [0, 1]),
          }}
        >
          MUITO CARO
        </div>
      ) : null}
    </Fundo>
  );
};

/* ------------------------------------------------------------------ */
/* Capela Sistina: as duas mãos da Criação de Adão em traço (homenagem desenhada, não é foto) */

const MAO = "M 0 70 C 40 62 90 58 130 64 L 300 80 C 322 82 330 96 318 104 C 312 108 300 108 290 107 L 170 104 " +
  "C 182 112 184 124 172 128 C 184 134 184 146 170 150 C 180 156 176 170 160 170 L 90 170 C 50 172 20 168 0 160 Z";

export const CapelaSistina: React.FC<{ beats: Beats }> = () => {
  const t = useMs();
  const e = kf(t, [0, 520], [0, 1], OUT);
  const brilho = kf(t, [440, 600, 900], [0, 1, 0.75], OUT);
  const gap = 46;
  return (
    <Fundo>
      <div style={{ position: "absolute", top: 330, left: 0, right: 0, textAlign: "center", fontFamily: "Anton", fontSize: 150, lineHeight: 1, color: FMT.traco, opacity: kf(t, [0, 200], [0, 1]) }}>
        CAPELA
        <div style={{ color: FMT.destaque }}>SISTINA</div>
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <g transform={`translate(${540 - gap / 2 - 330 - (1 - e) * 500} 760)`}>
          <path d={MAO} fill={FMT.painel} stroke={FMT.traco} strokeWidth={6} strokeLinejoin="round" />
        </g>
        <g transform={`translate(${540 + gap / 2 + 330 + (1 - e) * 500} 700) scale(-1 1)`}>
          <path d={MAO} fill={FMT.painel} stroke={FMT.traco} strokeWidth={6} strokeLinejoin="round" />
        </g>
        <circle cx={540} cy={800} r={10 + 26 * brilho} fill={FMT.destaque} opacity={0.35 * brilho} />
        <circle cx={540} cy={800} r={8 * brilho} fill={FMT.destaque} />
      </svg>
    </Fundo>
  );
};

export const ANIMACOES = { Subterraneo, Calendario, SiteIngresso, MuitoCaro, CapelaSistina } as const;
export type NomeAnimacao = keyof typeof ANIMACOES;
