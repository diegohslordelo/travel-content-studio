/**
 * Reel "Esse é o vídeo que eu queria ter visto antes de viajar para Madrid" (reels/antes-de-madrid/) · Narrado (Trello,
 * formato 04): a voz do Diego gravada no quarto sobre as imagens da viagem (Madrid, 19 a 22/03/2026), fotos da internet
 * com licença livre e animações do formato. Mesma linguagem dos Reels da Disney e do hambúrguer (padrão de edição de
 * 19/11/2026, CLAUDE.md, 12): corte seco na palavra, legenda que acende palavra a palavra, gancho em letras garrafais,
 * sem sombreado na base, imagens sem tratamento de cor. O DS V2 aparece só no CTA (placa + clack).
 *
 * Camadas: cenas (vídeo já recortado/estabilizado por reels/antes-de-madrid/scripts/reel.py, foto com panorâmica, ou
 * uma das animações: números, cardápio, resumo) · faixa da semana · rótulos · legenda · gancho · CTA. Tudo vem das props.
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
type Foto = { src: string; w: number; h: number; foco: [number, number]; opacidade: number };
/** Texto de uma tela de números: entra no instante da palavra; risca_em = a linha âmbar passa por cima (o valor "cai"). */
type ItemNumero = { texto: string; em: number; tam: number; y: number; cor: string; fonte: "titulo" | "texto"; risca_em?: number | null; some_em?: number | null };
type ItemCardapio = { texto: string; em: number };
type ItemResumo = { texto: string; tag?: string | null };
type Cena = {
  id: string;
  ini_q: number;
  fim_q: number;
  pre_q: number; // quadros antes do corte (a transição de entrada começa antes)
  tipo: "video" | "imagem" | "numeros" | "cardapio" | "resumo";
  src?: string;
  kb: [number, number];
  entrada?: Transicao;
  pan?: { de: [number, number]; para: [number, number]; w: number; h: number }; // foto: foco inicial e final (0–1), tamanho natural
  fundo?: Foto | null; // animações: foto em opacidade sobre o fundo escuro do formato
  numeros?: ItemNumero[];
  cardapio?: { titulo: string; itens: ItemCardapio[] };
  resumo?: { itens: ItemResumo[]; destaca_em: number; destaques: number[] };
};
type Rotulo = { texto: string; tam: number; y: number; cor?: string | null; em: number; ate: number };
type Semana = { em: number; ate: number; y: number; acende: { dia: number; em: number }[] };
export type PropsAntesMadrid = {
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
  semanas: Semana[];
  cta: { ini: number; rotulo: string; destino: string; entrada: number };
  mix: { voz_lufs: number; clack_db_rel: number };
  sfx: boolean;
};

export const propsVaziasAntesMadrid: PropsAntesMadrid = {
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
  semanas: [],
  cta: { ini: 0, rotulo: "", destino: "", entrada: 200 },
  mix: { voz_lufs: -14, clack_db_rel: -6 },
  sfx: false,
};

export const metadadosAntesMadrid: CalculateMetadataFunction<PropsAntesMadrid> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

const SOMBRA_TITULO = "0 3px 6px rgba(0,0,0,0.6), 0 6px 40px rgba(0,0,0,0.65), 0 0 80px rgba(0,0,0,0.35)";
const SOMBRA_LEGENDA = "0 2px 3px rgba(0,0,0,0.75), 0 3px 0 rgba(0,0,0,0.35), 0 4px 22px rgba(0,0,0,0.9), 0 0 40px rgba(0,0,0,0.45)";
const corDe = (c?: string | null) =>
  c === "ambar" ? COR.ambar : c === "traco" ? COR.traco : c === "preto" ? COR.preto : !c || c === "branco" ? COR.branco : c;

/** Chicote (panorâmica rápida): a cena nova entra pela direita, a anterior sai pela esquerda, com desfoque de movimento. */
const movimento = (p: number, entrando: boolean, w: number) => {
  const k = easeInOut(p);
  const desfoque = Math.min(18, 24 * Math.sin(Math.PI * clamp01(p)));
  return { x: entrando ? (1 - k) * w : -k * w, desfoque };
};

/** Fundo das animações: o fundo escuro do formato com uma foto da cena em opacidade (como no Reel do hambúrguer). */
const Fundo: React.FC<{ p: PropsAntesMadrid; f?: Foto | null; children?: React.ReactNode }> = ({ p, f, children }) => {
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

/** Números em tela cheia no instante da palavra (FORMATOS_REELS.md, 5): preço, horário, "GRÁTIS". Um valor pode ser riscado em âmbar. */
const NumerosTela: React.FC<{ p: PropsAntesMadrid; c: Cena; t: number }> = ({ p, c, t }) => {
  const tAbs = c.ini_q / p.fps + t;
  return (
    <Fundo p={p} f={c.fundo}>
      {(c.numeros ?? []).map((n, k) => {
        if (n.some_em != null && tAbs >= n.some_em + 0.12) return null;
        const e = ease((tAbs - n.em) / 0.16);
        const sai = n.some_em != null ? 1 - ease((tAbs - n.some_em) / 0.12) : 1;
        const risco = n.risca_em != null ? ease((tAbs - n.risca_em) / 0.16) : 0;
        const apaga = n.risca_em != null ? 1 - 0.5 * ease((tAbs - n.risca_em - 0.1) / 0.2) : 1;
        const fonte = n.fonte === "texto" ? `800 ${n.tam}px ${TEXTO}` : `400 ${n.tam}px ${TITULO}`;
        return (
          <div key={k} style={{ position: "absolute", left: 0, right: 0, top: n.y, textAlign: "center", opacity: e * sai }}>
            <span
              style={{
                position: "relative",
                display: "inline-block",
                font: fonte,
                lineHeight: 1,
                color: corDe(n.cor),
                opacity: apaga,
                scale: String(1.12 - 0.12 * e),
                whiteSpace: "nowrap",
                textShadow: "0 4px 30px rgba(0,0,0,0.45)",
              }}
            >
              {n.texto}
              {risco > 0 && (
                <span style={{ position: "absolute", left: "-4%", top: "50%", height: Math.max(10, n.tam * 0.05), width: `${108 * risco}%`, background: COR.ambar, borderRadius: 6, rotate: "-4deg" }} />
              )}
            </span>
          </div>
        );
      })}
    </Fundo>
  );
};

/** O que vem no menu del día, item a item quando é dito: cartão claro (como o cartão da notícia do hambúrguer) com um visto âmbar. */
const CardapioTela: React.FC<{ p: PropsAntesMadrid; c: Cena; t: number }> = ({ p, c, t }) => {
  const tAbs = c.ini_q / p.fps + t;
  const m = c.cardapio!;
  const e = ease(t / 0.22);
  return (
    <Fundo p={p} f={c.fundo}>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          marginInline: "auto",
          top: 420,
          width: 808,
          boxSizing: "border-box",
          padding: "44px 56px 30px",
          background: COR.traco,
          borderRadius: 14,
          boxShadow: "0 18px 60px rgba(0,0,0,0.55)",
          opacity: e,
          scale: String(1.06 - 0.06 * e),
          rotate: `${-1.5 * e}deg`,
        }}
      >
        <div style={{ font: `400 110px ${TITULO}`, lineHeight: 1, color: COR.preto, textAlign: "center" }}>{m.titulo}</div>
        <div style={{ height: 6, background: COR.preto, opacity: 0.85, margin: "26px 0 18px", borderRadius: 3 }} />
        {m.itens.map((it, k) => {
          const ek = ease((tAbs - it.em) / 0.16);
          const visto = ease((tAbs - it.em - 0.08) / 0.18);
          return (
            <div key={k} style={{ display: "flex", alignItems: "center", gap: 26, height: 96, opacity: ek, translate: `${(1 - ek) * -26}px 0` }}>
              <svg width={58} height={58} viewBox="0 0 58 58" style={{ flex: "none" }}>
                <rect x={3} y={3} width={52} height={52} rx={10} fill="none" stroke={COR.preto} strokeWidth={5} />
                <path d="M14 30 L25 41 L45 17" fill="none" stroke={COR.ambar} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - visto} />
              </svg>
              <div style={{ font: `800 60px ${TEXTO}`, color: COR.preto, whiteSpace: "nowrap" }}>{it.texto}</div>
            </div>
          );
        })}
      </div>
    </Fundo>
  );
};

/** Resumo das 3 dicas: na palavra "duas", as duas que dependem do dia da semana acendem em âmbar (com os dias) e a outra apaga. */
const ResumoTela: React.FC<{ p: PropsAntesMadrid; c: Cena; t: number }> = ({ p, c, t }) => {
  const tAbs = c.ini_q / p.fps + t;
  const r = c.resumo!;
  const d = ease((tAbs - r.destaca_em) / 0.2);
  return (
    <Fundo p={p} f={c.fundo}>
      {r.itens.map((it, k) => {
        const e = ease((t - 0.06 * k) / 0.18);
        const acende = r.destaques.includes(k);
        const bg = acende ? `rgba(224,174,92,${d})` : "rgba(236,229,216,0.10)";
        const cor = acende && d > 0.5 ? COR.preto : COR.traco;
        return (
          <div
            key={k}
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              marginInline: "auto",
              top: 470 + k * 190,
              width: 808,
              height: 150,
              boxSizing: "border-box",
              padding: "0 36px",
              display: "flex",
              alignItems: "center",
              gap: 30,
              borderRadius: 18,
              border: `5px solid ${acende ? COR.ambar : "rgba(236,229,216,0.55)"}`,
              background: bg,
              opacity: e * (acende ? 1 : 1 - 0.65 * d),
              translate: `${(1 - e) * 40}px 0`,
              scale: String(acende ? 1 + 0.04 * d : 1 - 0.04 * d),
            }}
          >
            <div style={{ font: `400 96px ${TITULO}`, lineHeight: 1, color: cor, width: 56, textAlign: "center" }}>{k + 1}</div>
            <div style={{ font: `800 54px ${TEXTO}`, color: cor, whiteSpace: "nowrap", flex: 1 }}>{it.texto}</div>
            {it.tag && <div style={{ font: `400 64px ${TITULO}`, color: COR.preto, opacity: d, whiteSpace: "nowrap" }}>{it.tag}</div>}
          </div>
        );
      })}
    </Fundo>
  );
};

const CenaConteudo: React.FC<{ p: PropsAntesMadrid; c: Cena; t: number; dur: number }> = ({ p, c, t, dur }) => {
  const z = lerp(t, 0, dur, c.kb[0], c.kb[1], clamp01);
  if (c.tipo === "numeros") return <NumerosTela p={p} c={c} t={t} />;
  if (c.tipo === "cardapio") return <CardapioTela p={p} c={c} t={t} />;
  if (c.tipo === "resumo") return <ResumoTela p={p} c={c} t={t} />;
  if (c.tipo === "imagem" && c.pan) {
    // foto preenche a altura (ou a largura, se for mais estreita que 9:16) e anda do foco inicial ao final
    const esc = Math.max(p.largura / c.pan.w, p.altura / c.pan.h);
    const W = c.pan.w * esc;
    const H = c.pan.h * esc;
    const fx = lerp(t, 0, dur, c.pan.de[0], c.pan.para[0], easeInOut);
    const fy = lerp(t, 0, dur, c.pan.de[1], c.pan.para[1], easeInOut);
    const x = Math.min(0, Math.max(p.largura - W, p.largura / 2 - fx * W));
    const y = Math.min(0, Math.max(p.altura - H, p.altura / 2 - fy * H));
    return (
      <AbsoluteFill style={{ scale: String(z) }}>
        <Img src={staticFile(c.src!)} style={{ position: "absolute", left: x, top: y, width: W, height: H }} />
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

const CenaReel: React.FC<{ p: PropsAntesMadrid; c: Cena; prox?: Cena }> = ({ p, c, prox }) => {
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
const Rotulos: React.FC<{ p: PropsAntesMadrid; tS: number }> = ({ p, tS }) => (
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
              color: corDe(r.cor),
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

const DIAS = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"];

/** Faixa da semana: os dias acendem em âmbar quando são ditos ("de segunda a quinta", "final de semana"). Centrada em x 540, 776 px. */
const FaixaSemana: React.FC<{ p: PropsAntesMadrid; tS: number }> = ({ p, tS }) => (
  <>
    {p.semanas
      .filter((s) => tS >= s.em && tS < s.ate)
      .map((s, k) => {
        const e = ease((tS - s.em) / 0.16);
        return (
          <div key={k} style={{ position: "absolute", left: 0, right: 0, top: s.y, display: "flex", justifyContent: "center", gap: 8, opacity: e, translate: `0 ${(1 - e) * 20}px` }}>
            {DIAS.map((d, i) => {
              const a = s.acende.find((x) => x.dia === i);
              const on = a ? ease((tS - a.em) / 0.1) : 0;
              return (
                <div
                  key={d}
                  style={{
                    width: 104,
                    height: 96,
                    boxSizing: "border-box",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    borderRadius: 14,
                    border: `4px solid ${on > 0.5 ? COR.ambar : "rgba(236,229,216,0.7)"}`,
                    background: on > 0 ? `rgba(224,174,92,${on})` : "rgba(11,10,9,0.55)",
                    font: `800 38px ${TEXTO}`,
                    color: on > 0.5 ? COR.preto : COR.traco,
                    scale: String(1 + 0.08 * on * (1 - ease((tS - (a?.em ?? 0) - 0.1) / 0.2))),
                  }}
                >
                  {d}
                </div>
              );
            })}
          </div>
        );
      })}
  </>
);

/** Legenda que acende com a voz: o grupo aparece branco e cada palavra fica âmbar quando é dita. */
const Legenda: React.FC<{ p: PropsAntesMadrid; tS: number }> = ({ p, tS }) => {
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
        // parada: o grupo só aparece (opacidade) e a palavra só muda de cor. Na REV1 a palavra dita subia 3 px e o
        // grupo crescia de 94% a 100%; nas falas rápidas (as comidas) a legenda parecia tremer (Diego, REV2).
        opacity: e,
        whiteSpace: "nowrap",
      }}
    >
      {g.p.map((w, i) => {
        const k = ease((tS - w.i + 0.02) / 0.08);
        return (
          <span key={i} style={{ color: k >= 1 ? COR.ambar : k <= 0 ? COR.branco : mistura(k) }}>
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

/** Gancho: a 1ª frase em letras garrafais (Anton, x 72), cada linha entra quando é dita (como o da Grand-Place). */
const Gancho: React.FC<{ p: PropsAntesMadrid; tS: number }> = ({ p, tS }) => {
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

export const ReelAntesMadrid: React.FC<PropsAntesMadrid> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.cenas.length) return <AbsoluteFill style={{ background: COR.preto }} />;
  const tS = q / fps;
  const ctaQ = Math.round(p.cta.ini * fps);
  return (
    <AbsoluteFill style={{ background: COR.preto }}>
      {p.cenas.map((c, k) => (
        <Sequence key={c.id} from={c.ini_q - c.pre_q} durationInFrames={c.fim_q - c.ini_q + c.pre_q} premountFor={30} name={c.id}>
          <CenaReel p={p} c={c} prox={p.cenas[k + 1]} />
        </Sequence>
      ))}
      <FaixaSemana p={p} tS={tS} />
      <Rotulos p={p} tS={tS} />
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
