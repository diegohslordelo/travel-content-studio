/**
 * Reel do hambúrguer (reels/hamburguer-madrid/) · Narrado (Trello, formato 04): a voz do Diego gravada no quarto
 * (06/12/2026) sobre as imagens da Hundred Burgers, em Madrid (20/03/2026). Mesma linguagem do Reel da Disney
 * (padrão de edição de 19/11/2026, CLAUDE.md, 12): corte seco na palavra, legenda que acende palavra a palavra, gancho
 * em letras garrafais, sem sombreado na base, imagens sem tratamento de cor. O DS V2 aparece só no CTA (placa + clack).
 * Camadas: cenas (vídeo já recortado/estabilizado por reels/hamburguer-madrid/scripts/reel.py, foto com panorâmica
 * ou a animação da conta) · rótulos (nomes e números na palavra) · notícia · legenda · gancho · CTA. Tudo vem das props.
 */
import React from "react";
import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, CalculateMetadataFunction, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Placa } from "../ds/Placa";
import { Som } from "../ds/Som";
import { COR, TEXTO, TITULO, clamp01, ease, easeInOut, lerp } from "./estilo";

type Palavra = { t: string; i: number; f: number };
type Grupo = { p: Palavra[]; ini: number; fim: number };
type Transicao = "chicote";
type Cena = {
  id: string;
  ini_q: number;
  fim_q: number;
  pre_q: number; // quadros antes do corte (a transição de entrada começa antes)
  tipo: "video" | "imagem" | "conta" | "fundo" | "horario";
  src?: string;
  kb: [number, number];
  entrada?: Transicao;
  pan?: { de: [number, number]; para: [number, number]; w: number; h: number }; // foto: foco inicial e final (0–1), tamanho natural
};
type Rotulo = { texto: string; tam: number; y: number; cor?: string | null; em: number; ate: number };
type Noticia = { em: number; ate: number; veiculo: string; data: string; titulo: string; destaque: string; marcar: number };
type FundoAnim = { src: string; w: number; h: number; foco: [number, number]; opacidade: number };
type Horario = { de: string; para: string; troca: number };
type Conta = { ini: number; valor_em: number; euro: number; real: number; real_em: number; itens: { texto: string; em: number }[] };
export type PropsHamburguer = {
  versao: string;
  fps: number;
  largura: number;
  altura: number;
  quadros: number;
  cenas: Cena[];
  transDur: { chicote: number };
  gancho: { topo: number; fim: number; linhas: { texto: string; tam: number; em: number; cor?: string | null }[] };
  legendas: Grupo[];
  legendaY: number;
  rotulos: Rotulo[];
  noticia: Noticia | null;
  conta: Conta | null;
  horario: Horario | null;
  fundoAnim: FundoAnim | null;
  cta: { ini: number; rotulo: string; destino: string; entrada: number };
  mix: { voz_lufs: number; clack_db_rel: number };
  sfx: boolean;
};

export const propsVaziasHamburguer: PropsHamburguer = {
  versao: "A",
  fps: 30,
  largura: 1080,
  altura: 1920,
  quadros: 30,
  cenas: [],
  transDur: { chicote: 0.24 },
  gancho: { topo: 250, fim: 0, linhas: [] },
  legendas: [],
  legendaY: 1320,
  rotulos: [],
  noticia: null,
  conta: null,
  horario: null,
  fundoAnim: null,
  cta: { ini: 0, rotulo: "", destino: "", entrada: 200 },
  mix: { voz_lufs: -14, clack_db_rel: -6 },
  sfx: false,
};

export const metadadosHamburguer: CalculateMetadataFunction<PropsHamburguer> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

const SOMBRA_TITULO = "0 3px 6px rgba(0,0,0,0.6), 0 6px 40px rgba(0,0,0,0.65), 0 0 80px rgba(0,0,0,0.35)";
const SOMBRA_LEGENDA = "0 2px 3px rgba(0,0,0,0.75), 0 3px 0 rgba(0,0,0,0.35), 0 4px 22px rgba(0,0,0,0.9), 0 0 40px rgba(0,0,0,0.45)";

/** Chicote (panorâmica rápida): a cena nova entra pela direita, a anterior sai pela esquerda, com desfoque de movimento. */
const movimento = (p: number, entrando: boolean, w: number) => {
  const k = easeInOut(p);
  const desfoque = Math.min(18, 24 * Math.sin(Math.PI * clamp01(p)));
  return { x: entrando ? (1 - k) * w : -k * w, desfoque };
};

/** Fundo das animações: o fundo escuro do formato com a foto do salão da Hundred por cima, em opacidade (pedido do Diego, 07/12/2026). */
const Fundo: React.FC<{ p: PropsHamburguer; children?: React.ReactNode }> = ({ p, children }) => {
  const f = p.fundoAnim;
  let img = null;
  if (f) {
    const esc = Math.max(p.largura / f.w, p.altura / f.h);
    const W = f.w * esc;
    const H = f.h * esc;
    const x = Math.min(0, Math.max(p.largura - W, p.largura / 2 - f.foco[0] * W));
    const y = Math.min(0, Math.max(p.altura - H, p.altura / 2 - f.foco[1] * H));
    img = <Img src={staticFile(f.src)} style={{ position: "absolute", left: x, top: y, width: W, height: H, opacity: f.opacidade }} />;
  }
  return (
    <AbsoluteFill style={{ background: COR.fundo }}>
      {img}
      {children}
    </AbsoluteFill>
  );
};

const fmt = (v: number) => v.toFixed(2).replace(".", ",");

/** A conta em tela cheia (FORMATOS_REELS.md, 5: número grande no instante da palavra): € conta até o valor, o real entra logo depois, os itens quando são ditos. */
const ContaTela: React.FC<{ p: PropsHamburguer; t: number }> = ({ p, t }) => {
  const c = p.conta!;
  const tAbs = c.ini + t;
  // o valor sobe desde o início da cena e para no valor exato quando ele é dito
  const sobe = Math.max(0.5, c.valor_em - c.ini);
  const v = c.euro * ease((tAbs - (c.valor_em - sobe)) / sobe);
  const eR = ease((tAbs - c.real_em) / 0.18);
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", top: 400, left: 0, right: 0, textAlign: "center", font: `400 300px ${TITULO}`, lineHeight: 1, color: COR.ambar, scale: String(0.9 + 0.1 * ease(t / 0.2)) }}>
        € {fmt(v)}
      </div>
      <div style={{ position: "absolute", top: 730, left: 0, right: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 26, opacity: eR, translate: `0 ${(1 - eR) * 30}px` }}>
        {/* "≈" desenhado: a Anton não tem o glifo */}
        <svg width={78} height={70} viewBox="0 0 78 70" style={{ marginTop: 6 }}>
          {[22, 48].map((y) => (
            <path key={y} d={`M6 ${y} C 18 ${y - 14}, 30 ${y - 14}, 39 ${y} S 60 ${y + 14}, 72 ${y}`} stroke={COR.traco} strokeWidth={11} fill="none" strokeLinecap="round" />
          ))}
        </svg>
        <div style={{ font: `400 150px ${TITULO}`, lineHeight: 1, color: COR.traco }}>R$ {fmt(c.real)}</div>
      </div>
      {c.itens.map((it, k) => {
        const e = ease((tAbs - it.em) / 0.14);
        return (
          <div
            key={k}
            style={{ position: "absolute", top: 950 + k * 82, left: 0, right: 0, textAlign: "center", font: `800 58px ${TEXTO}`, color: COR.traco, opacity: e, translate: `0 ${(1 - e) * 18}px` }}
          >
            {(k ? "+ " : "") + it.texto}
          </div>
        );
      })}
    </Fundo>
  );
};

/** Horário em tela cheia (FORMATOS_REELS.md, 5): o horário em que chegamos fica na tela; na palavra "21h" ele sobe riscado e o novo entra em âmbar. */
const HorarioTela: React.FC<{ p: PropsHamburguer; c: Cena; t: number }> = ({ p, c, t }) => {
  const h = p.horario!;
  const tAbs = c.ini_q / p.fps + t;
  const k = ease((tAbs - h.troca) / 0.28); // 0 → 1 na troca
  const risco = ease((tAbs - h.troca) / 0.16);
  const e21 = ease((tAbs - h.troca - 0.08) / 0.2);
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 700 - 300 * k, textAlign: "center" }}>
        <span style={{ position: "relative", display: "inline-block", font: `400 ${300 - 150 * k}px ${TITULO}`, lineHeight: 1, color: COR.traco, opacity: 1 - 0.45 * k }}>
          {h.de}
          <span style={{ position: "absolute", left: "-4%", top: "52%", height: 12, width: `${108 * risco}%`, background: COR.ambar, borderRadius: 6 }} />
        </span>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", font: `400 380px ${TITULO}`, lineHeight: 1, color: COR.ambar, opacity: e21, scale: String(1.15 - 0.15 * e21) }}>
        {h.para}
      </div>
    </Fundo>
  );
};

const CenaConteudo: React.FC<{ p: PropsHamburguer; c: Cena; t: number; dur: number }> = ({ p, c, t, dur }) => {
  const z = lerp(t, 0, dur, c.kb[0], c.kb[1], clamp01);
  if (c.tipo === "conta") return <ContaTela p={p} t={t} />;
  if (c.tipo === "horario") return <HorarioTela p={p} c={c} t={t} />;
  if (c.tipo === "fundo") return <Fundo p={p} />;
  if (c.tipo === "imagem" && c.pan) {
    const W = (c.pan.w * p.altura) / c.pan.h;
    const fx = lerp(t, 0, dur, c.pan.de[0], c.pan.para[0], clamp01);
    const x = Math.min(0, Math.max(p.largura - W, p.largura / 2 - fx * W));
    return (
      <AbsoluteFill style={{ scale: String(z) }}>
        <Img src={staticFile(c.src!)} style={{ position: "absolute", left: x, top: 0, width: W, height: p.altura }} />
      </AbsoluteFill>
    );
  }
  return (
    // imagem do acervo sem tratamento de cor (Diego, 19/11/2026): só recorte, estabilização e aproximação
    <AbsoluteFill style={{ scale: String(z) }}>
      <Video src={staticFile(c.src!)} muted style={{ width: p.largura, height: p.altura }} />
    </AbsoluteFill>
  );
};

const Cena: React.FC<{ p: PropsHamburguer; c: Cena; prox?: Cena }> = ({ p, c, prox }) => {
  const q = useCurrentFrame(); // relativo ao início da Sequence (= ini_q - pre_q)
  const qCena = q - c.pre_q;
  const dur = (c.fim_q - c.ini_q) / p.fps;
  const t = qCena / p.fps;
  let x = 0;
  let desfoque = 0;
  if (c.entrada && qCena < 0) ({ x, desfoque } = movimento(1 + t / p.transDur[c.entrada], true, p.largura));
  if (prox?.entrada) {
    const d = p.transDur[prox.entrada];
    if (t > dur - d) ({ x, desfoque } = movimento((t - (dur - d)) / d, false, p.largura));
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden", translate: `${x}px 0px`, filter: desfoque > 0.3 ? `blur(${desfoque}px)` : undefined }}>
      <CenaConteudo p={p} c={c} t={Math.max(0, t)} dur={dur} />
    </AbsoluteFill>
  );
};

/** Nomes e números ditos na fala (FORMATOS_REELS.md, 6: só o que está na fala), em Anton, no centro do canvas (x 540). */
const Rotulos: React.FC<{ p: PropsHamburguer; tS: number }> = ({ p, tS }) => (
  <>
    {p.rotulos
      .filter((r) => tS >= r.em && tS < r.ate)
      .map((r, k) => {
        const e = ease((tS - r.em) / 0.14);
        return (
          <div
            key={k}
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: r.y,
              textAlign: "center",
              font: `400 ${r.tam}px ${TITULO}`,
              lineHeight: 1,
              color: r.cor ?? COR.branco,
              textShadow: SOMBRA_TITULO,
              opacity: e,
              scale: String(1.12 - 0.12 * e),
              whiteSpace: "nowrap",
            }}
          >
            {r.texto}
          </div>
        );
      })}
  </>
);

/** A notícia do 3º título (pedido do Diego): cartão com o título real entre aspas, veículo e data; o trecho que prova a fala é marcado em âmbar quando ele diz "3 anos". */
const NoticiaCartao: React.FC<{ p: PropsHamburguer; tS: number }> = ({ p, tS }) => {
  const n = p.noticia;
  if (!n || tS < n.em || tS >= n.ate) return null;
  const e = ease((tS - n.em) / 0.22);
  const flash = 1 - clamp01((tS - n.em) / 0.12);
  const m = easeInOut((tS - n.marcar) / 0.45);
  const i = n.titulo.indexOf(n.destaque);
  const antes = i >= 0 ? n.titulo.slice(0, i) : n.titulo;
  const depois = i >= 0 ? n.titulo.slice(i + n.destaque.length) : "";
  return (
    <>
      <AbsoluteFill style={{ background: COR.branco, opacity: 0.55 * flash }} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          marginInline: "auto",
          top: 560,
          width: 808,
          boxSizing: "border-box",
          padding: "40px 46px 46px",
          background: COR.traco,
          borderRadius: 14,
          boxShadow: "0 18px 60px rgba(0,0,0,0.55)",
          opacity: e,
          scale: String(1.08 - 0.08 * e),
          rotate: `${-2 * e}deg`,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", font: `800 30px ${TEXTO}`, color: COR.preto, opacity: 0.6, letterSpacing: 1 }}>
          <span>{n.veiculo.toUpperCase()}</span>
          <span>{n.data}</span>
        </div>
        <div style={{ marginTop: 22, font: `800 50px ${TEXTO}`, lineHeight: 1.2, color: COR.preto }}>
          “{antes}
          {i >= 0 && (
            <span
              style={{
                backgroundImage: `linear-gradient(${COR.ambar}, ${COR.ambar})`,
                backgroundRepeat: "no-repeat",
                backgroundSize: `${m * 100}% 100%`,
                boxDecorationBreak: "clone",
                WebkitBoxDecorationBreak: "clone",
                padding: "0 4px",
              }}
            >
              {n.destaque}
            </span>
          )}
          {depois}”
        </div>
      </div>
    </>
  );
};

/** Legenda que acende com a voz: o grupo aparece branco e cada palavra fica âmbar quando é dita. */
const Legenda: React.FC<{ p: PropsHamburguer; tS: number }> = ({ p, tS }) => {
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
        // sem degradê e sem caixa: só a sombra nas letras (Diego, 19/11/2026)
        textShadow: SOMBRA_LEGENDA,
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

const mistura = (k: number) => {
  const a = [255, 255, 255];
  const b = [0xe0, 0xae, 0x5c];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(",")})`;
};

/** Gancho: a 1ª frase em letras garrafais (Anton, x 72), cada linha entra quando é dita; a palavra do veredito em âmbar. */
const Gancho: React.FC<{ p: PropsHamburguer; tS: number }> = ({ p, tS }) => {
  const g = p.gancho;
  if (!g.linhas.length || tS >= g.fim) return null;
  const sai = lerp(tS, g.fim - 0.08, g.fim, 1, 0, clamp01);
  return (
    <div style={{ opacity: sai }}>
      <div style={{ position: "absolute", left: 72, right: 72, top: g.topo, textShadow: SOMBRA_TITULO }}>
        {g.linhas.map((l, k) => {
          const e = l.em <= 0 ? 1 : ease((tS - l.em) / 0.16);
          return (
            <div key={k} style={{ font: `400 ${l.tam}px ${TITULO}`, lineHeight: 1.02, color: l.cor ?? COR.branco, opacity: e, translate: `0 ${(1 - e) * 24}px`, whiteSpace: "nowrap" }}>
              {l.texto}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const ReelHamburguer: React.FC<PropsHamburguer> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.cenas.length) return <AbsoluteFill style={{ background: COR.preto }} />;
  const tS = q / fps;
  const ctaQ = Math.round(p.cta.ini * fps);
  return (
    <AbsoluteFill style={{ background: COR.preto }}>
      {p.cenas.map((c, k) => (
        <Sequence key={c.id} from={c.ini_q - c.pre_q} durationInFrames={c.fim_q - c.ini_q + c.pre_q} premountFor={30} name={c.id}>
          <Cena p={p} c={c} prox={p.cenas[k + 1]} />
        </Sequence>
      ))}
      <Rotulos p={p} tS={tS} />
      <NoticiaCartao p={p} tS={tS} />
      <Legenda p={p} tS={tS} />
      <Gancho p={p} tS={tS} />
      {/* CTA: único lugar do Reel com o DS V2 (placa de direção com verbo + módulo de seta; Chegada; clack) */}
      <Sequence from={ctaQ} name="CTA (DS V2)">
        <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} modulo="seta" entrada={p.cta.entrada} />
        <Som nome="clack" em={p.cta.entrada + 280} relDb={p.mix.clack_db_rel} refLufs={p.mix.voz_lufs} />
      </Sequence>
      <Audio src={staticFile("voz.wav")} />
      {p.sfx && <Audio src={staticFile("sfx.wav")} />}
    </AbsoluteFill>
  );
};
