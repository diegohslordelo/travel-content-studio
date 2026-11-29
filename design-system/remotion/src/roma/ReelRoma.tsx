/**
 * Reel "Não vá pra Roma sem saber disso" (reels/roma-dicas/) · Tela verde (Trello, formato 02): o Diego gravado no quarto
 * (29/11/2026), recortado por IA (RobustVideoMatting, reels/roma-dicas/scripts/recorte.py) e fixo no canto inferior direito,
 * com as imagens de Roma atrás, cada uma caindo na palavra que mostra. Pedido do Diego (29/11/2026): gancho escrito
 * "Não vá pra Roma sem saber disso" com uma palavra em amarelo mostarda; tudo muito bem ilustrado; legenda que acende
 * palavra a palavra; sempre em tela verde, ele no canto inferior direito; sem o som keen.
 * Padrão de edição (CLAUDE.md, 12): corte seco na palavra, imagens sem tratamento de cor, sem sombreado na base da tela
 * (a sombra das letras fica), sem música. O DS V2 aparece só no CTA final (placa + clack).
 * Camadas: fundo (vídeo do acervo, foto ou animação) · etiquetas e título · Diego · legenda · gancho · CTA. Tudo vem das props (_tmp/props.json).
 */
import React from "react";
import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, CalculateMetadataFunction, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Placa } from "../ds/Placa";
import { Som } from "../ds/Som";
import { COR, SOMBRA_LETRA, SOMBRA_TITULO, TEXTO, TITULO, clamp01, ease, lerp } from "./estilo";
import { Bilhete, Calendario, Cartao, Cartoes, Chips, Etiqueta, Etiquetas, Ingressos, Mapa, Titulo } from "./Graficos";

type Palavra = { t: string; i: number; f: number };
type Grupo = { p: Palavra[]; ini: number; fim: number };
type Grafico =
  | { nome: "cartoes"; cartoes: Cartao[] }
  | { nome: "mapa"; modo: "tres" | "trastevere"; sol?: number[]; pulso?: number; pino?: number }
  | { nome: "ingressos"; abre: number }
  | { nome: "calendario"; modo: "programar" | "dias"; marca?: number; dias?: number; numero?: string; rotulo?: string; em?: number }
  | { nome: "bilhete"; bilhete: { numero: string; titulo: string; em: number; itens: [string, number][] } }
  | { nome: "link"; chips: [string, number][] };
type Cena = {
  id: string;
  tipo: "video" | "foto" | "grafico";
  ini_q: number;
  fim_q: number;
  kb: [number, number];
  video?: string;
  desfoque?: number;
  veu?: number;
  foto?: string;
  foco?: [number, number];
  grafico?: Grafico;
  etiquetas?: Etiqueta[];
  titulo?: { texto: string; em: number };
};
type TrechoDiego = { ini_q: number; fim_q: number; w: number; x: number; y: number };
export type PropsRoma = {
  fps: number;
  largura: number;
  altura: number;
  quadros: number;
  cenas: Cena[];
  gancho: { topo: number; fim: number; linhas: { texto: string; tam: number; em: number; cor?: string | null }[] };
  legendas: Grupo[];
  legendaY: number;
  diego: { video: string; trechos: TrechoDiego[] };
  cta: { ini: number; rotulo: string; destino: string; entrada: number; trocas: { em: number; rotulo?: string; destino: string }[] };
  mix: { voz_lufs: number; clack_db_rel: number };
  sfx: boolean;
};

export const propsVaziasRoma: PropsRoma = {
  fps: 30,
  largura: 1080,
  altura: 1920,
  quadros: 30,
  cenas: [],
  gancho: { topo: 300, fim: 0, linhas: [] },
  legendas: [],
  legendaY: 1020,
  diego: { video: "", trechos: [] },
  cta: { ini: 0, rotulo: "", destino: "", entrada: 200, trocas: [] },
  mix: { voz_lufs: -14, clack_db_rel: -6 },
  sfx: false,
};

export const metadadosRoma: CalculateMetadataFunction<PropsRoma> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

/** Fundo de uma cena: vídeo do acervo (já recortado e estabilizado) ou foto, com aproximação lenta e linear; sem nenhum ajuste de cor. */
const Fundo: React.FC<{ p: PropsRoma; c: Cena }> = ({ p, c }) => {
  const q = useCurrentFrame(); // relativo ao início da cena
  const dur = (c.fim_q - c.ini_q) / p.fps;
  const z = lerp(q / p.fps, 0, dur, c.kb[0], c.kb[1], (k) => clamp01(k));
  const desf = c.desfoque ?? 0;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ scale: String(desf ? 1.12 : z), filter: desf ? `blur(${desf}px)` : undefined }}>
        {c.video && <Video src={staticFile(c.video)} muted style={{ width: p.largura, height: p.altura }} />}
        {c.foto && <Img src={staticFile(c.foto)} style={{ width: p.largura, height: p.altura, objectFit: "cover", objectPosition: `${(c.foco?.[0] ?? 0.5) * 100}% ${(c.foco?.[1] ?? 0.5) * 100}%` }} />}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CenaRoma: React.FC<{ p: PropsRoma; c: Cena }> = ({ p, c }) => {
  const q = useCurrentFrame();
  const tS = (c.ini_q + q) / p.fps; // tempo do Reel
  const ini = c.ini_q / p.fps;
  const g = c.grafico;
  return (
    <AbsoluteFill>
      {(c.video || c.foto) && <Fundo p={p} c={c} />}
      {/* véu escuro sobre a imagem de Roma atrás das animações (pedido do Diego: nada de fundo preto; 60% de transparência) */}
      {c.veu ? <AbsoluteFill style={{ background: COR.fundo, opacity: c.veu }} /> : null}
      {g?.nome === "cartoes" && <Cartoes tS={tS} cartoes={g.cartoes} />}
      {g?.nome === "mapa" && <Mapa tS={tS} ini={ini} transparente={!!c.video} modo={g.modo} sol={g.sol} pulso={g.pulso} pino={g.pino} />}
      {g?.nome === "ingressos" && <Ingressos tS={tS} ini={ini} abre={g.abre} transparente={!!c.video} />}
      {g?.nome === "calendario" && <Calendario tS={tS} ini={ini} transparente={!!c.video} {...g} />}
      {g?.nome === "bilhete" && <Bilhete tS={tS} b={g.bilhete} />}
      {g?.nome === "link" && <Chips tS={tS} chips={g.chips} />}
      {c.etiquetas && <Etiquetas tS={tS} etiquetas={c.etiquetas} />}
      {c.titulo && <Titulo tS={tS} texto={c.titulo.texto} em={c.titulo.em} />}
    </AbsoluteFill>
  );
};

/**
 * O Diego recortado, no canto inferior direito. A faixa diego.webm já está na linha do tempo do Reel (mesmos cortes da voz);
 * cada trecho tem a sua posição, para a cabeça ficar do mesmo tamanho e no mesmo lugar em todas as tomadas. A borda esquerda
 * do quadro da gravação (ombro e braço cortados) some num degradê da máscara, em vez de um corte reto.
 */
const Diego: React.FC<{ p: PropsRoma }> = ({ p }) => {
  const q = useCurrentFrame();
  const tr = p.diego.trechos.find((t) => q >= t.ini_q && q < t.fim_q) ?? p.diego.trechos[p.diego.trechos.length - 1];
  if (!tr) return null;
  const h = (tr.w * 16) / 9;
  return (
    <div style={{ position: "absolute", left: tr.x, top: tr.y, width: tr.w, height: h,
      maskImage: "linear-gradient(to right, transparent 0%, black 13%, black 100%)", WebkitMaskImage: "linear-gradient(to right, transparent 0%, black 13%, black 100%)",
      filter: "drop-shadow(0 0 18px rgba(0,0,0,0.35))" }}>
      <OffthreadVideo src={staticFile(p.diego.video)} transparent muted style={{ width: tr.w, height: h }} />
    </div>
  );
};

/** Legenda que acende com a voz: o grupo (1 a 4 palavras) aparece branco e cada palavra fica âmbar quando é dita. */
const Legenda: React.FC<{ p: PropsRoma; tS: number }> = ({ p, tS }) => {
  const g = p.legendas.find((x) => tS >= x.ini && tS < x.fim);
  if (!g) return null;
  const e = ease((tS - g.ini) / 0.12);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: p.legendaY, translate: "0 -50%", textAlign: "center", padding: "0 90px", font: `800 66px ${TEXTO}`,
      lineHeight: 1.1, textShadow: SOMBRA_LETRA, scale: String(0.94 + 0.06 * e), opacity: e, whiteSpace: "nowrap" }}>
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

/** Gancho em letras garrafais (Anton, x 72), cada linha entra quando é dita; a palavra de peso em âmbar (o "amarelo mostarda"). */
const Gancho: React.FC<{ p: PropsRoma; tS: number }> = ({ p, tS }) => {
  const g = p.gancho;
  if (!g.linhas.length || tS >= g.fim) return null;
  const sai = lerp(tS, g.fim - 0.08, g.fim, 1, 0, (k) => clamp01(k));
  return (
    <div style={{ opacity: sai, position: "absolute", left: 72, right: 72, top: g.topo, textShadow: SOMBRA_TITULO }}>
      {g.linhas.map((l, k) => {
        const e = l.em <= 0 ? 1 : ease((tS - l.em) / 0.16);
        return (
          <div key={k} style={{ font: `400 ${l.tam}px ${TITULO}`, lineHeight: 1.02, color: l.cor ?? COR.branco, opacity: e, translate: `0 ${(1 - e) * 24}px` }}>
            {l.texto}
          </div>
        );
      })}
    </div>
  );
};

export const ReelRoma: React.FC<PropsRoma> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.cenas.length) return <AbsoluteFill style={{ background: COR.preto }} />;
  const tS = q / fps;
  const ctaQ = Math.round(p.cta.ini * fps);
  return (
    <AbsoluteFill style={{ background: COR.preto }}>
      {p.cenas.map((c) => (
        <Sequence key={c.id} from={c.ini_q} durationInFrames={c.fim_q - c.ini_q} premountFor={30} name={c.id}>
          <CenaRoma p={p} c={c} />
        </Sequence>
      ))}
      <Diego p={p} />
      <Legenda p={p} tS={tS} />
      <Gancho p={p} tS={tS} />
      {/* CTA: único lugar do Reel com o DS V2 (2.7: placa de direção com verbo + módulo de seta; Chegada; troca de texto; clack) */}
      <Sequence from={ctaQ} name="CTA (DS V2)">
        <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} modulo="seta" entrada={p.cta.entrada} trocas={p.cta.trocas} />
        <Som nome="clack" em={p.cta.entrada + 280} relDb={p.mix.clack_db_rel} refLufs={p.mix.voz_lufs} />
      </Sequence>
      <Audio src={staticFile("voz.wav")} />
      {p.sfx && <Audio src={staticFile("sfx.wav")} />}
    </AbsoluteFill>
  );
};
