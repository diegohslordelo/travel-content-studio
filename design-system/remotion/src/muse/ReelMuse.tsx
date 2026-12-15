/**
 * Reel do Muse gestor de viagens (reels/muse-gestor/) · plano de corte do Diego (reels/muse-gestor/PLANO_DE_CORTE.md),
 * com a mistura de composições pedida por ele: tela dividida (produto em cima, Diego embaixo), produto em tela cheia e
 * Diego em tela cheia (layout "diego"), escolhidas pelo que a fala mostra; no fim, o CTA sobre o painel desfocado.
 * Fontes do DS V2 em todo o Reel (estilo.ts). Edição natural (CLAUDE.md, 12): corte seco, legenda que acende palavra a
 * palavra com a voz, sem sombreado na base da tela e sem tratamento de cor nas imagens. Tudo vem das props
 * (reels/muse-gestor/_tmp/props_<versão>.json).
 */
import React from "react";
import { Video } from "@remotion/media";
import { AbsoluteFill, CalculateMetadataFunction, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Placa } from "../ds/Placa";
import { COR as COR_DS } from "../ds/tokens";
import { COR, SOMBRA_LEGENDA_CLARO, SOMBRA_TEXTO, TEXTO, TIPO, TITULO, clamp01, ease, easeInOut, lerp } from "./estilo";

type Palavra = { t: string; i: number; f: number };
type Grupo = { p: Palavra[]; ini: number; fim: number };
type Janela = { de: number; para: number; t0: number; t1: number };
type Cena = {
  id: string;
  ini_q: number;
  fim_q: number;
  layout: "dividida" | "cheia" | "diego" | "cta";
  video: string | null; // trecho da gravação de tela, 1080 × 2348, começando no corte (null no layout "diego")
  janela: Janela; // linha da tela (px, largura 1080) no topo do quadro
  zoom: [number, number];
  origem: [number, number]; // no quadro
};
type Linha = { texto: string; tam: number; em: number; cor?: string | null };
type Titulo = { tipo: "gancho" | "titulo" | "rotulo"; ini: number; fim: number; numero?: string | null; linhas: Linha[]; sai?: boolean };
type Veu = { ini: number; fim: number };
export type PropsMuse = {
  fps: number;
  largura: number;
  altura: number;
  quadros: number;
  seamY: number;
  diegoY: number;
  telaAltura: number;
  legendaY: { dividida: number; cheia: number };
  tituloY: number;
  cenas: Cena[];
  titulos: Titulo[];
  veus: Veu[];
  legendas: Grupo[];
  logo: { ini: number; fim: number; x: number; y: number } | null;
  mascote?: { ini: number; fim: number; x: number; y: number; d: number } | null;
  cta: { ini: number; rotulo: string; destino: string; entrada: number };
};

export const propsVaziasMuse: PropsMuse = {
  fps: 30,
  largura: 1080,
  altura: 1920,
  quadros: 30,
  seamY: 1150,
  diegoY: 690,
  telaAltura: 2348,
  legendaY: { dividida: 1186, cheia: 1320 },
  tituloY: 284,
  cenas: [],
  titulos: [],
  veus: [],
  legendas: [],
  logo: null,
  mascote: null,
  cta: { ini: 0, rotulo: "", destino: "", entrada: 120 },
};

export const metadadosMuse: CalculateMetadataFunction<PropsMuse> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

/** O app: trecho da gravação de tela na largura do quadro, com janela (rolagem) e aproximação lenta. Nada desenhado em cima. */
const Tela: React.FC<{ p: PropsMuse; c: Cena; altura: number; desfoque?: number }> = ({ p, c, altura, desfoque }) => {
  const q = useCurrentFrame();
  const t = q / p.fps;
  const dur = (c.fim_q - c.ini_q) / p.fps;
  const y = lerp(t, c.janela.t0, c.janela.t1, c.janela.de, c.janela.para, easeInOut);
  const z = lerp(t, 0, dur, c.zoom[0], c.zoom[1], (k) => clamp01(k));
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: p.largura, height: altura, overflow: "hidden", background: "#F4F1EA" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: p.largura, height: altura, scale: String(z), transformOrigin: `${c.origem[0]}px ${c.origem[1]}px`, filter: desfoque ? `blur(${desfoque}px)` : undefined }}>
        <div style={{ position: "absolute", left: 0, top: -y, width: p.largura, height: p.telaAltura }}>
          {/* gravação de tela sem tratamento de cor: só enquadramento (CLAUDE.md, 12) */}
          <Video src={staticFile(c.video as string)} muted style={{ width: p.largura, height: p.telaAltura, display: "block" }} />
        </div>
      </div>
    </div>
  );
};

/** O Diego embaixo: o vídeo decupado inteiro (mesmo tempo do Reel), deslocado para o rosto ficar logo abaixo da costura. */
const Diego: React.FC<{ p: PropsMuse; c: Cena }> = ({ p, c }) => (
  <div style={{ position: "absolute", left: 0, top: p.seamY, width: p.largura, height: p.altura - p.seamY, overflow: "hidden", background: COR.preto }}>
    <div style={{ position: "absolute", left: 0, top: p.diegoY - p.seamY, width: p.largura, height: 1920 }}>
      <Video src={staticFile("diego.mp4")} trimBefore={c.ini_q} muted style={{ width: p.largura, height: 1920, display: "block" }} />
    </div>
  </div>
);

/** Diego em tela cheia (FORMATOS_REELS.md, 4): o quadro inteiro da gravação, com aproximação lenta e linear (zoom da cena). */
const DiegoCheio: React.FC<{ p: PropsMuse; c: Cena }> = ({ p, c }) => {
  const q = useCurrentFrame();
  const z = c.zoom[0] + (c.zoom[1] - c.zoom[0]) * clamp01(q / Math.max(1, c.fim_q - c.ini_q));
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: COR.preto }}>
      <AbsoluteFill style={{ scale: String(z), transformOrigin: `${c.origem[0]}px ${c.origem[1]}px` }}>
        <Video src={staticFile("diego.mp4")} trimBefore={c.ini_q} muted style={{ width: p.largura, height: p.altura, display: "block" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CenaMuse: React.FC<{ p: PropsMuse; c: Cena }> = ({ p, c }) => {
  if (c.layout === "diego") return <DiegoCheio p={p} c={c} />;
  if (c.layout === "dividida") {
    return (
      <AbsoluteFill>
        <Tela p={p} c={c} altura={p.seamY} />
        <Diego p={p} c={c} />
        {/* costura: linha de 6 px, preto a 55% (FORMATOS_REELS.md, 2) */}
        <div style={{ position: "absolute", left: 0, right: 0, top: p.seamY - 3, height: 6, background: "rgba(0,0,0,0.55)" }} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <Tela p={p} c={c} altura={p.altura} desfoque={c.layout === "cta" ? 18 : undefined} />
    </AbsoluteFill>
  );
};

/** Legenda que acende com a voz: o grupo (1 a 4 palavras) aparece branco e cada palavra fica âmbar quando é dita. */
const Legenda: React.FC<{ p: PropsMuse; tS: number }> = ({ p, tS }) => {
  const g = p.legendas.find((x) => tS >= x.ini && tS < x.fim);
  if (!g) return null;
  const c = p.cenas.find((x) => tS * p.fps >= x.ini_q && tS * p.fps < x.fim_q);
  const y = c && c.layout === "dividida" ? p.legendaY.dividida : p.legendaY.cheia;
  // sobre o app claro sem véu (produto em tela cheia), o halo é mais denso; sobre o Diego ou o véu, a sombra do DS
  const veu = p.veus.some((v) => tS >= v.ini && tS < v.fim);
  const claro = !!c && c.layout === "cheia" && !veu;
  const e = ease((tS - g.ini) / 0.12);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: y,
        translate: "0 -50%",
        textAlign: "center",
        fontFamily: TEXTO, // Barlow 700 56 px (DS V2, TIPO.caption)
        fontWeight: TIPO.caption.fontWeight,
        fontSize: TIPO.caption.fontSize,
        lineHeight: TIPO.caption.lineHeight,
        letterSpacing: TIPO.caption.letterSpacing,
        textShadow: claro ? SOMBRA_LEGENDA_CLARO : SOMBRA_TEXTO,
        scale: String(0.94 + 0.06 * e),
        opacity: e,
        whiteSpace: "nowrap",
      }}
    >
      {g.p.map((w, i) => {
        const k = ease((tS - w.i + 0.02) / 0.08); // acende em 80 ms, no início da palavra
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

/** Texto na tela da tabela do plano: gancho (linha a linha no tempo da fala; Barlow Condensed 800, TIPO.h1/display) e títulos e
 * rótulos 01/02/03 (Barlow Condensed 700, TIPO.h2). Alinhados à esquerda em x 72. Não aparece sobre o Diego em tela cheia. */
const Titulos: React.FC<{ p: PropsMuse; tS: number }> = ({ p, tS }) => {
  const ti = p.titulos.find((x) => tS >= x.ini && tS < x.fim);
  if (!ti) return null;
  const saida = ti.sai ? 1 - ease((tS - (ti.fim - 0.16)) / 0.16) : 1; // some antes do véu abrir
  return (
    <div style={{ position: "absolute", left: 72, right: 72, top: p.tituloY }}>
      {ti.linhas.map((l, k) => {
        const e = ease((tS - l.em) / 0.16);
        const tipo = ti.tipo === "gancho" ? TIPO.h1 : TIPO.h2;
        const cor = l.cor === "ambar" ? COR.ambar : COR.branco;
        return (
          <div
            key={k}
            style={{
              fontFamily: TITULO,
              fontWeight: tipo.fontWeight,
              fontSize: l.tam,
              lineHeight: tipo.lineHeight,
              letterSpacing: tipo.letterSpacing,
              color: cor,
              textShadow: SOMBRA_TEXTO,
              opacity: e * saida,
              translate: `0 ${(1 - e) * 24}px`,
              whiteSpace: "nowrap",
            }}
          >
            {ti.numero && k === 0 ? <span style={{ color: COR.ambar }}>{ti.numero + " · "}</span> : null}
            {l.texto}
          </div>
        );
      })}
    </div>
  );
};

/** Véu do DS (grafite #121317 a 63%, opacity.op-scrim) sobre a área do produto enquanto há título ou logo por cima
 * (pedido do Diego, 15/12/2026). Na tela dividida cobre só o produto; o Diego embaixo fica limpo. Entra e sai em 160 ms. */
const VeuProduto: React.FC<{ p: PropsMuse; tS: number }> = ({ p, tS }) => {
  const v = p.veus.find((x) => tS >= x.ini && tS < x.fim + 0.16);
  if (!v) return null;
  const c = p.cenas.find((x) => tS * p.fps >= x.ini_q && tS * p.fps < x.fim_q);
  if (!c || c.layout === "diego" || c.layout === "cta") return null;
  // véu contínuo entre sobreposições coladas: não pisca no meio
  const colado = p.veus.some((x) => x !== v && Math.abs(x.ini - v.fim) < 0.05);
  const anterior = p.veus.some((x) => x !== v && Math.abs(x.fim - v.ini) < 0.05);
  const ent = anterior || v.ini < 1e-3 ? 1 : ease((tS - v.ini) / 0.16);
  const sai = colado ? 0 : ease((tS - v.fim) / 0.16);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: p.largura, height: c.layout === "dividida" ? p.seamY : p.altura, background: COR_DS.scrim, opacity: ent * (1 - sai) }} />
  );
};

/** O Jolly, mascote do Muse (recortado da gravação de tela do app), salta no gancho quando o Diego diz "Muse":
 * mola 0 → 115% → 95% → 100% em 440 ms, sobe 40 px e gira de −12° a 0; depois balança de leve até o corte. */
const Mascote: React.FC<{ p: PropsMuse; tS: number }> = ({ p, tS }) => {
  const m = p.mascote;
  if (!m || tS < m.ini || tS >= m.fim) return null;
  const d = tS - m.ini;
  const escala =
    d < 0.22 ? lerp(d, 0, 0.22, 0, 1.15) : d < 0.34 ? lerp(d, 0.22, 0.34, 1.15, 0.95, easeInOut) : lerp(d, 0.34, 0.44, 0.95, 1, easeInOut);
  const giro = d < 0.3 ? lerp(d, 0, 0.3, -12, 4) : d < 0.5 ? lerp(d, 0.3, 0.5, 4, 0, easeInOut) : Math.sin((d - 0.5) * 3.2) * 2.5;
  const sobe = lerp(d, 0, 0.3, 40, 0) + (d > 0.5 ? Math.sin((d - 0.5) * 4.2) * 6 : 0);
  return (
    <Img
      src={staticFile("img/muse_mascote.png")}
      style={{
        position: "absolute",
        left: m.x - m.d / 2,
        top: m.y - m.d / 2 + sobe,
        width: m.d,
        height: m.d,
        borderRadius: "50%",
        boxShadow: "0 16px 40px rgba(0,0,0,0.35), 0 4px 10px rgba(0,0,0,0.2)",
        scale: String(Math.max(0, escala)),
        rotate: `${giro}deg`,
        opacity: clamp01(d / 0.08),
      }}
    />
  );
};

/** O Muse aparece quando o Diego diz quem ele é: ícone oficial (PNG recortado da página da Meta) num cartão branco que salta. */
const LogoMuse: React.FC<{ p: PropsMuse; tS: number }> = ({ p, tS }) => {
  const L = p.logo;
  if (!L || tS < L.ini || tS > L.fim + 0.3) return null;
  const d = tS - L.ini;
  // entrada 420 ms: 0,4 → 1,08 → 1 com giro de −8° a 0; saída 240 ms: encolhe e some
  const ent = d < 0.26 ? lerp(d, 0, 0.26, 0.4, 1.08) : lerp(d, 0.26, 0.42, 1.08, 1, easeInOut);
  const sai = tS > L.fim ? ease((tS - L.fim) / 0.24) : 0;
  const escala = ent * (1 - 0.25 * sai);
  const opac = clamp01(d / 0.12) * (1 - sai);
  const giro = lerp(d, 0, 0.42, -8, 0);
  const flutua = Math.sin(d * 2.4) * 6;
  return (
    <div
      style={{
        position: "absolute",
        left: L.x - 190,
        top: L.y - 236 + flutua,
        width: 380,
        height: 472,
        borderRadius: 56,
        background: "#FFFFFF",
        boxShadow: "0 18px 50px rgba(0,0,0,0.35), 0 4px 12px rgba(0,0,0,0.2)",
        scale: String(escala),
        rotate: `${giro}deg`,
        opacity: opac,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <Img src={staticFile("img/muse_logo.png")} style={{ width: 300, height: 300 * (673 / 520) }} />
    </div>
  );
};

export const ReelMuse: React.FC<PropsMuse> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.cenas.length) return <AbsoluteFill style={{ background: COR.preto }} />;
  const tS = q / fps;
  const ctaQ = Math.round(p.cta.ini * fps);
  return (
    <AbsoluteFill style={{ background: COR.preto }}>
      {p.cenas.map((c) => (
        <Sequence key={c.id} from={c.ini_q} durationInFrames={c.fim_q - c.ini_q} premountFor={30} name={c.id}>
          <CenaMuse p={p} c={c} />
        </Sequence>
      ))}
      <VeuProduto p={p} tS={tS} />
      <Titulos p={p} tS={tS} />
      <Mascote p={p} tS={tS} />
      <LogoMuse p={p} tS={tS} />
      {/* CTA: único lugar do Reel com o DS V2 (2.7: placa de direção com verbo + módulo de seta; Chegada) */}
      <Sequence from={ctaQ} name="CTA (DS V2)">
        <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} modulo="seta" entrada={p.cta.entrada} />
      </Sequence>
      <Legenda p={p} tS={tS} />
    </AbsoluteFill>
  );
};
