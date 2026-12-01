/**
 * Reel narrado (Trello, formato 04) na linguagem do formato, com o padrão de edição de 19/11/2026 (CLAUDE.md, 12):
 * - corte seco na palavra; transição só onde há motivo (Mergulho, Luz de passagem, Chicote, Clarão de volta);
 * - legenda que acompanha a voz: o grupo aparece branco e a palavra dita fica âmbar;
 * - sem sombreado na base da tela e sem caixa atrás da legenda (a sombra nas letras fica);
 * - imagens sem tratamento de cor (só a conversão técnica HLG → SDR, feita antes, no ffmpeg);
 * - gancho em letras garrafais, linha a linha no tempo da fala;
 * - DS V2 só no CTA (placa, legenda do DS e o clack da placa).
 * Props: reels/<reel>/revN/_tmp/props.json (gerado pelo revN.py). Tempos em ms na linha do tempo do Reel.
 */
import React from "react";
import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Easing, Img, Sequence, staticFile, useVideoConfig, CalculateMetadataFunction } from "remotion";
import { kf, useMs } from "../ds/tempo";
import { useDesfoqueX } from "../ds/material";
import { Placa } from "../ds/Placa";
import { LegendaPadrao } from "../ds/Legendas";
import { ANIMACOES, FundoTransparente, NomeAnimacao } from "./Animacoes";
import { FMT, SOMBRA_LETRA, SOMBRA_TITULO } from "./fontes";

const OUT = Easing.out(Easing.cubic);
const IN = Easing.in(Easing.cubic);
const INOUT = Easing.inOut(Easing.cubic);

export type TipoTransicao = "mergulho" | "luz" | "chicote" | "clarao";

export type CenaNarrado = {
  id: string;
  tipo: "video" | "foto" | "anim";
  arquivo?: string;
  /** ms na linha do tempo (corte de entrada e de saída). */
  ini: number;
  fim: number;
  /** ms de mídia antes/depois do corte (alças para o Chicote). */
  alcaAntes?: number;
  alcaDepois?: number;
  /** Ken Burns: escala no início e no fim da cena; foco em fração da tela (0–1). */
  zoom?: [number, number];
  foco?: [number, number];
  anim?: NomeAnimacao;
  beats?: Record<string, number>;
  params?: Record<string, unknown>;
  entrada?: TipoTransicao;
  saida?: TipoTransicao;
};

export type LinhaGancho = { texto: string; em: number; tam: number; destaque?: boolean };
export type BlocoGancho = { ini: number; fim: number; topo: number; linhas: LinhaGancho[] };
export type PalavraLeg = { t: string; ini: number; fim: number };
export type GrupoLeg = { ini: number; fim: number; palavras: PalavraLeg[] };
export type SomNarrado = { arquivo: string; em: number; volume: number };
export type GrupoDS = { texto: string; ini: number; fim: number; palavras?: number[] };

export type PropsNarrado = {
  duracaoMs: number;
  voz: string;
  sons: SomNarrado[];
  cenas: CenaNarrado[];
  transicoes: { tipo: TipoTransicao; em: number }[];
  gancho: BlocoGancho[];
  legendas: GrupoLeg[];
  legendaY: number;
  /** "tudo": Reel inteiro (prévia SDR). "graficos": sem os vídeos do acervo (transparente onde eles entram), para compor sobre o HDR. */
  camada?: "tudo" | "graficos";
  cta: { ini: number; placaEm: number; rotulo?: string; destino: string; legendaDS: GrupoDS[] } | null;
};

export const propsNarradoVazias: PropsNarrado = {
  duracaoMs: 2000,
  voz: "",
  sons: [],
  cenas: [],
  transicoes: [],
  gancho: [],
  legendas: [],
  legendaY: 1320,
  cta: null,
};

export const metadadosNarrado: CalculateMetadataFunction<PropsNarrado> = ({ props }) => ({
  durationInFrames: Math.max(1, Math.round((props.duracaoMs * 30) / 1000)),
  fps: 30,
});

const q = (ms: number, fps: number) => Math.round((ms * fps) / 1000);

/* ---------------- transições (na própria cena) ---------------- */

const DUR_MERGULHO = 320;
const DUR_CHICOTE = 100; // cada lado do corte (= alça)
const DUR_CLARAO = 170;

/** Escala, desfoque e deslocamento da cena por causa das transições de entrada e saída. tc = ms desde o corte de entrada. */
const efeitoTransicao = (c: CenaNarrado, tc: number) => {
  const dur = c.fim - c.ini;
  let escala = 1;
  let blur = 0;
  let blurX = 0;
  let x = 0;
  let brilho = 1;
  // MERGULHO: a cena que sai avança e desfoca; a que entra nasce de dentro dela (escala 1,35 → 1)
  if (c.saida === "mergulho") {
    const p = kf(tc, [dur - DUR_MERGULHO, dur], [0, 1], IN);
    escala *= 1 + 0.9 * p;
    blur = Math.max(blur, 16 * p);
  }
  if (c.entrada === "mergulho") {
    const p = kf(tc, [0, DUR_MERGULHO], [1, 0], OUT);
    escala *= 1 + 0.35 * p;
    blur = Math.max(blur, 16 * p);
  }
  // CHICOTE: as duas cenas correm para a esquerda com desfoque direcional, pico no corte
  if (c.saida === "chicote") {
    const u = kf(tc, [dur - DUR_CHICOTE, dur + DUR_CHICOTE], [0, 1], INOUT);
    x = -1080 * u;
    blurX = Math.max(blurX, 40 * Math.sin(Math.PI * u));
  }
  if (c.entrada === "chicote") {
    const u = kf(tc, [-DUR_CHICOTE, DUR_CHICOTE], [0, 1], INOUT);
    x = 1080 * (1 - u);
    blurX = Math.max(blurX, 40 * Math.sin(Math.PI * u));
  }
  // CLARÃO DE VOLTA: o 1º quadro da cena que entra vem superexposto e volta ao normal em 170 ms
  if (c.entrada === "clarao") {
    brilho = kf(tc, [0, DUR_CLARAO], [2.4, 1], OUT);
  }
  return { escala, blur, blurX, x, brilho };
};

/* ---------------- cenas ---------------- */

const Cena: React.FC<{ c: CenaNarrado; camada: "tudo" | "graficos" }> = ({ c, camada }) => {
  const t = useMs();
  const tc = t - (c.alcaAntes ?? 0);
  const dur = c.fim - c.ini;
  const { escala, blur, blurX, x, brilho } = efeitoTransicao(c, tc);
  const { defs, filter } = useDesfoqueX(blurX);
  const [z0, z1] = c.zoom ?? [1, 1];
  const kb = kf(tc, [0, dur], [z0, z1]);
  const [fx, fy] = c.foco ?? [0.5, 0.5];
  const filtros = [blur > 0.05 ? `blur(${blur}px)` : "", brilho !== 1 ? `brightness(${brilho})` : "", filter ?? ""].filter(Boolean).join(" ");

  let conteudo: React.ReactNode = null;
  if (c.tipo === "video" && camada === "graficos") {
    return null; // o vídeo do acervo entra por baixo, em HDR, sem passar pelo navegador
  }
  if (c.tipo === "video" && c.arquivo) {
    conteudo = <Video src={staticFile(c.arquivo)} muted objectFit="cover" style={{ width: "100%", height: "100%" }} />;
  } else if (c.tipo === "foto" && c.arquivo && c.params?.cartao) {
    // cartão (FORMATOS_REELS, 3): a foto inteira, sem recorte, sobre o fundo do formato; o Ken Burns age dentro dele
    const prop = Number(c.params.proporcao ?? 1.5);
    const larg = 936;
    const alt = larg / prop;
    return (
      <AbsoluteFill style={{ background: FMT.fundo, overflow: "hidden" }}>
        {defs}
        {/* a própria foto, com opacidade, no fundo (nunca fundo preto liso; Diego, 30/11/2026) */}
        <AbsoluteFill style={{ transform: `scale(${1.25 * kb})` }}>
          <Img src={staticFile(c.arquivo)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
        <AbsoluteFill style={{ background: FMT.fundo, opacity: 0.4 }} />
        <div
          style={{
            position: "absolute",
            left: 72,
            top: Math.max(260, 760 - alt / 2),
            width: larg,
            height: alt,
            borderRadius: 28,
            overflow: "hidden",
            boxShadow: "0 30px 60px rgba(0,0,0,0.55)",
            transform: `translateX(${x}px) scale(${escala})`,
            filter: filtros || undefined,
          }}
        >
          <Img src={staticFile(c.arquivo)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${kb})` }} />
        </div>
      </AbsoluteFill>
    );
  } else if (c.tipo === "foto" && c.arquivo) {
    conteudo = <Img src={staticFile(c.arquivo)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />;
  } else if (c.tipo === "anim" && c.anim) {
    const A = ANIMACOES[c.anim] as React.FC<Record<string, unknown>>;
    const fundo = c.params?.fundo as string | undefined;
    const veu = Number(c.params?.veu ?? 0.4);
    const kbFundo = kf(tc, [0, dur], [1.0, 1.07]);
    const fundoVideo = !!fundo && /\.mp4$/.test(fundo);
    conteudo = fundo ? (
      <AbsoluteFill>
        {/* imagem de Roma atrás da animação, com véu escuro de 40% (pedido do Diego: nada de fundo preto). Vídeo do acervo:
            na camada "graficos" ele entra por baixo, em HDR; aqui só o véu. */}
        {fundoVideo && camada === "graficos" ? null : (
          <AbsoluteFill style={{ transform: `scale(${kbFundo})` }}>
            {fundoVideo ? (
              <Video src={staticFile(fundo)} muted objectFit="cover" style={{ width: "100%", height: "100%" }} />
            ) : (
              <Img src={staticFile(fundo)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            )}
          </AbsoluteFill>
        )}
        <AbsoluteFill style={{ background: FMT.fundo, opacity: veu }} />
        <FundoTransparente.Provider value>
          <A beats={c.beats ?? {}} {...(c.params ?? {})} />
        </FundoTransparente.Provider>
      </AbsoluteFill>
    ) : (
      <A beats={c.beats ?? {}} {...(c.params ?? {})} />
    );
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {defs}
      <AbsoluteFill
        style={{
          transform: `translateX(${x}px) scale(${kb * escala})`,
          transformOrigin: `${fx * 100}% ${fy * 100}%`,
          filter: filtros || undefined,
        }}
      >
        {conteudo}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- Luz de passagem (camada por cima das cenas) ---------------- */

/** REFERENCIA_EDICAO_FORMATOS.md, 10.4: entrada 3 quadros (8% → pico), pico ≤ 4 quadros a 85% com o corte no meio, saída 4 quadros. */
const LuzDePassagem: React.FC<{ em: number }> = ({ em }) => {
  const { fps } = useVideoConfig();
  const t = useMs();
  const f = 1000 / fps;
  const ini = em - 5 * f;
  const a = kf(t, [ini, ini + 3 * f, ini + 7 * f, ini + 11 * f], [0.08, 0.85, 0.85, 0], [OUT, OUT, IN]);
  if (t < ini || t > ini + 11 * f) return null;
  const desce = kf(t, [ini, ini + 3 * f], [0.25, 1.2], OUT);
  const recua = kf(t, [ini + 7 * f, ini + 11 * f], [1, 0.3], IN);
  return (
    <AbsoluteFill
      style={{
        opacity: a,
        background: `radial-gradient(ellipse ${150 * recua}% ${110 * desce * recua}% at 18% 0%, rgba(255,206,128,1) 0%, rgba(255,170,80,0.95) 45%, rgba(255,140,50,0.0) 100%)`,
        mixBlendMode: "screen",
      }}
    />
  );
};

/* ---------------- gancho ---------------- */

/** Gancho em letras garrafais (Anton, x 72), cada linha entra quando é dita; a linha de peso em âmbar. Igual aos Reels da Disney e de Roma. */
const Gancho: React.FC<{ blocos: BlocoGancho[] }> = ({ blocos }) => {
  const t = useMs();
  const b = blocos.find((x) => t >= x.ini && t < x.fim);
  if (!b) return null;
  const sai = kf(t, [b.fim - 80, b.fim], [1, 0]);
  return (
    <div style={{ opacity: sai, position: "absolute", left: 72, right: 72, top: b.topo, textShadow: SOMBRA_TITULO }}>
      {b.linhas.map((l, k) => {
        const e = l.em <= b.ini ? 1 : kf(t, [l.em, l.em + 160], [0, 1], OUT);
        return (
          <div key={k} style={{ font: `400 ${l.tam}px Anton`, lineHeight: 1.02, whiteSpace: "nowrap", color: l.destaque ? FMT.destaque : "#FFFFFF", opacity: e, translate: `0 ${(1 - e) * 24}px` }}>
            {l.texto}
          </div>
        );
      })}
    </div>
  );
};

/* ---------------- legenda que acompanha a voz ---------------- */

const mistura = (k: number) => {
  const a = [255, 255, 255];
  const b = [0xe0, 0xae, 0x5c];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(",")})`;
};

/** Legenda que acende com a voz: o grupo (1 a 4 palavras) aparece branco e cada palavra fica âmbar quando é dita, e assim fica.
 * Inter 800 66 px, centro x 540, y 1320, sombra das letras (sem caixa, sem degradê). Igual aos Reels da Disney e de Roma. */
const Legenda: React.FC<{ grupos: GrupoLeg[]; y: number }> = ({ grupos, y }) => {
  const t = useMs();
  const g = grupos.find((x) => t >= x.ini && t < x.fim);
  if (!g) return null;
  const e = kf(t, [g.ini, g.ini + 120], [0, 1], OUT);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, translate: "0 -50%", textAlign: "center", padding: "0 90px", font: "800 66px Inter",
      lineHeight: 1.1, textShadow: SOMBRA_LETRA, scale: String(0.94 + 0.06 * e), opacity: e, whiteSpace: "nowrap" }}>
      {g.palavras.map((w, i) => {
        const k = kf(t, [w.ini - 20, w.ini + 60], [0, 1], OUT); // acende em 80 ms, no início da palavra
        const atual = t >= w.ini && t < w.fim;
        return (
          <React.Fragment key={i}>
            {i ? " " : null}
            <span style={{ color: k >= 1 ? FMT.destaque : k <= 0 ? "#FFFFFF" : mistura(k), display: "inline-block", translate: `0 ${atual ? -3 : 0}px` }}>{w.t}</span>
          </React.Fragment>
        );
      })}
    </div>
  );
};

/* ---------------- composição ---------------- */

export const Narrado: React.FC<PropsNarrado> = (p) => {
  const { fps } = useVideoConfig();
  const ctaQ = p.cta ? q(p.cta.ini, fps) : Infinity;
  return (
    <AbsoluteFill style={{ background: p.camada === "graficos" ? "transparent" : "#000" }}>
      {p.cenas.map((c) => {
        const de = q(c.ini - (c.alcaAntes ?? 0), fps);
        const ate = q(c.fim + (c.alcaDepois ?? 0), fps);
        return (
          <Sequence key={c.id} from={de} durationInFrames={Math.max(1, ate - de)} name={`cena ${c.id}`}>
            <Cena c={c} camada={p.camada ?? "tudo"} />
          </Sequence>
        );
      })}
      {p.transicoes
        .filter((x) => x.tipo === "luz")
        .map((x, i) => (
          <LuzDePassagem key={`luz${i}`} em={x.em} />
        ))}
      <Gancho blocos={p.gancho} />
      <Sequence durationInFrames={Math.min(ctaQ, q(p.duracaoMs, fps))} name="legenda" layout="none">
        <Legenda grupos={p.legendas} y={p.legendaY} />
      </Sequence>
      {p.cta ? (
        <Sequence from={ctaQ} name="CTA (DS V2)">
          <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} entrada={p.cta.placaEm - p.cta.ini} />
          <LegendaPadrao modo="palavra" grupos={p.cta.legendaDS.map((g) => ({ ...g, ini: g.ini - p.cta!.ini, fim: g.fim - p.cta!.ini, palavras: g.palavras?.map((w) => w - p.cta!.ini) }))} />
        </Sequence>
      ) : null}
      {p.voz ? <Audio src={staticFile(p.voz)} /> : null}
      {p.sons.map((s, i) => (
        <Sequence key={`som${i}`} from={Math.max(0, q(s.em, fps))} layout="none" name={`som ${s.arquivo}`}>
          <Audio src={staticFile(s.arquivo)} volume={s.volume} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
