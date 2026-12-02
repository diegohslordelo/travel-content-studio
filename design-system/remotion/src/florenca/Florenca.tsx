/**
 * Reel "Florença não quer você lá" · tela dividida (reels/florenca-nao-quer-voce/rev1).
 * Mesma estrutura do Reel "A Disney de Paris não quer você lá" (src/disney/Disney.tsx no branch da Disney), que teve
 * 43,5 mil visualizações: Diego desde o 1º quadro, corte no meio da sentada, print que cai, gato dos pulos, selo da dica,
 * tela cheia de recompensa, palavra-chave em dupla tipografia e o DS V2 só no CTA (placa + clack).
 * Pedidos do Diego (01/12/2026) e padrão de edição de 19/11/2026:
 * - nenhuma edição de cor: nem no vídeo dele (já editado) nem no acervo; só a conversão técnica HLG → SDR aprovada;
 * - sem grão, sem degradê escuro e sem caixa atrás do texto (a sombra das letras fica);
 * - legenda que acende palavra a palavra com a voz; gancho que aparece linha a linha no tempo da fala;
 * - "Rapaz, é gente, viu, véi." em preto e branco; animações sempre sobre imagem de Florença em opacidade;
 * - sem o som "keen" (o Diego adiciona) e sem música.
 * Camadas: Diego (vídeo contínuo das falas decupadas) · apoio (acervo, print ou animação) · legenda · gancho · CTA.
 */
import React from "react";
import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, CalculateMetadataFunction, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Placa, Modulo } from "../ds/Placa";
import { Som } from "../ds/Som";
import { DicaOuro, Gato3, Linha, Mapa, MapaReal, Marca, Mercado, Moradores, PrintCai, Relogio, Transporte, pop } from "./Graficos";
import { PALETA, SERIFA, SOMBRA_GANCHO, SOMBRA_TEXTO, TEXTO, TITULO, brancoParaAmbar, clamp, ease, easeInOut, lerp } from "./estilo";

type PalavraLeg = { texto: string; ini: number; fim: number };
type Grupo = { palavras: PalavraLeg[]; ini: number; fim: number };
type Transicao = "whip" | "zoom" | "dissolve";
type Carimbo = { texto: string; em: number; cor?: "vermelho" | "ambar"; x: number; y: number; giro?: number; tam?: number };
type Cena = {
  id: string;
  tipo: "broll" | "foto" | "fala" | "anim";
  ini_q: number;
  fim_q: number;
  extra_q?: number;
  arquivo?: string;
  layout?: "full" | "split";
  kb?: [number, number];
  foco?: [number, number];
  foco_fim?: [number, number];
  foto?: string;
  anim?: "print" | "moradores" | "gato3" | "relogio" | "mapa" | "mapa_real" | "transporte" | "ouro" | "mercado";
  fundo?: string;
  dados?: {
    print?: string;
    w0?: number;
    h0?: number;
    W?: number;
    x?: number;
    y?: number;
    colX?: number;
    colY?: number;
    colW?: number;
    marcas?: Marca[];
    linhas?: Linha[];
    de?: [number, number];
    para?: [number, number];
    semHora?: boolean;
    pinos?: string[];
    /** chave em `imagens` do print do mapa (anim "mapa_real") */
    mapa?: string;
    estacao?: boolean;
    cheia?: boolean;
  };
  /** ponto (0–1) para onde a aproximação lenta do plano caminha (ex.: o Duomo na vista do Piazzale) */
  kbOrigem?: [number, number];
  fita?: { em: number; y: number; giro: number; lado: "esq" | "dir" }[];
  numero?: number;
  marcos?: Record<string, number>;
  transicao?: Transicao;
  saida?: Transicao | null;
  letreiro?: { texto: string; tam: number; em: number; cor?: string }[];
  carimbos?: Carimbo[];
  /** crédito de foto da internet (licença livre), pequeno no canto da imagem */
  credito?: string;
};
type Bloco = { linhas: string[]; tamanhos: number[]; cores: string[]; tempos: number[]; ini: number };
type Chave = { ini: number; fim: number; tempos: number[]; linhas: { texto: string; estilo: "titulo" | "serifa" | "rotulo" }[] };

export type PropsFlorenca = {
  fps: number;
  largura: number;
  altura: number;
  costura: number;
  rostoY: number;
  quadros: number;
  cenas: Cena[];
  imagens: Record<string, { arquivo: string }>;
  gancho: Bloco[];
  fimGancho: number;
  ganchoTopo: number;
  legendas: Grupo[];
  chaves: Chave[];
  pb: [number, number][];
  cta: { ini: number; rotulo: string; destino: string; modulo: Modulo; entrada: number };
  mix: { voz_lufs: number; clack_db_rel: number };
  sfx: boolean;
};

export const propsVaziasFlorenca: PropsFlorenca = {
  fps: 30,
  largura: 1080,
  altura: 1920,
  costura: 900,
  rostoY: 680,
  quadros: 30,
  cenas: [],
  imagens: {},
  gancho: [],
  fimGancho: 0,
  ganchoTopo: 275,
  legendas: [],
  chaves: [],
  pb: [],
  cta: { ini: 0, rotulo: "", destino: "", modulo: "seta", entrada: 0 },
  mix: { voz_lufs: -16, clack_db_rel: -6 },
  sfx: false,
};

export const metadadosFlorenca: CalculateMetadataFunction<PropsFlorenca> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

const posicaoFala = (c: Cena): "cheia" | "baixo" | "fora" => {
  if (c.tipo === "fala") return "cheia";
  if (c.layout === "split") return "baixo";
  return "fora";
};

/** Diego: um único vídeo contínuo (as falas decupadas), reposicionado a cada cena; sem zoom e sem filtro (pedido dele). */
const Fala: React.FC<{ p: PropsFlorenca; cena: Cena; tS: number }> = ({ p, cena, tS }) => {
  const pos = posicaoFala(cena);
  const hBaixo = p.altura - p.costura;
  const desl = Math.round(hBaixo * 0.42 - p.rostoY); // rosto a 42% da metade de baixo
  const box: React.CSSProperties = pos === "baixo" ? { top: p.costura, height: hBaixo } : { top: 0, height: p.altura };
  const video: React.CSSProperties = pos === "baixo" ? { translate: `0 ${desl}px` } : {};
  const pb = p.pb.some(([a, b]) => tS >= a && tS < b); // "Rapaz, é gente, viu, véi." em preto e branco (pedido do Diego)
  return (
    <div style={{ position: "absolute", left: 0, width: p.largura, overflow: "hidden", opacity: pos === "fora" ? 0 : 1, ...box }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: p.largura, height: p.altura, filter: pb ? "grayscale(1)" : undefined, ...video }}>
        <Video src={staticFile("fala.mp4")} muted style={{ width: p.largura, height: p.altura }} />
      </div>
    </div>
  );
};

const Foto: React.FC<{ src: string; w: number; h: number; t: number; dur: number; kb?: [number, number]; foco?: [number, number]; focoFim?: [number, number] }> = ({
  src,
  w,
  h,
  t,
  dur,
  kb = [1, 1.05],
  foco = [0.5, 0.5],
  focoFim,
}) => {
  const z = lerp(t, 0, dur, kb[0], kb[1], (x) => x);
  const fim = focoFim ?? foco;
  const fx = lerp(t, 0, dur, foco[0], fim[0], easeInOut);
  const fy = lerp(t, 0, dur, foco[1], fim[1], easeInOut);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, overflow: "hidden", background: PALETA.preto }}>
      <Img
        src={staticFile(src)}
        style={{
          width: w,
          height: h,
          objectFit: "cover",
          objectPosition: `${fx * 100}% ${fy * 100}%`,
          scale: String(z),
          transformOrigin: `${fx * 100}% ${fy * 100}%`,
        }}
      />
    </div>
  );
};

/** Quadros de entrada de cada transição (a saída usa o extra_q que o preparar.py dá à cena que sai). */
const ENTRADA_Q: Partial<Record<Transicao, number>> = { whip: 8, zoom: 12 };
const DESLOC_WHIP = 420;

/** Invólucro de transição da imagem de apoio (whip, zoom, dissolve), como no Reel da Disney. */
const Apoio: React.FC<{ p: PropsFlorenca; cena: Cena }> = ({ p, cena }) => {
  const q = useCurrentFrame();
  const durQ = cena.fim_q - cena.ini_q;
  let estilo: React.CSSProperties = {};
  let blurX = 0;
  let z = 1;
  const eQ = cena.transicao ? ENTRADA_Q[cena.transicao] : undefined;
  if (eQ && q < eQ) {
    const e = easeInOut(q / eQ);
    if (cena.transicao === "whip") {
      estilo = { translate: `${(1 - e) * DESLOC_WHIP}px 0`, opacity: Math.min(1, 0.2 + e * 1.4) };
      blurX = (1 - e) * 38;
    } else if (cena.transicao === "zoom") {
      estilo = { scale: String(1.22 - 0.22 * e), opacity: e, filter: `blur(${(1 - e) * 14}px)` };
    }
  }
  if (q >= durQ && cena.extra_q) {
    const e = easeInOut(clamp((q - durQ) / cena.extra_q));
    z = 2;
    if (cena.saida === "whip") {
      estilo = { translate: `${-e * DESLOC_WHIP}px 0`, opacity: 1 - e };
      blurX = e * 38;
    } else if (cena.saida === "dissolve") {
      estilo = { opacity: 1 - e };
    } else if (cena.saida === "zoom") {
      estilo = { scale: String(1 + 0.5 * e), opacity: 1 - e, filter: `blur(${e * 16}px)`, transformOrigin: "540px 760px" };
    }
  }
  const filtroId = `mb-${cena.id}`;
  return (
    <div style={{ position: "absolute", inset: 0, zIndex: z }}>
      {blurX > 0.5 && (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={filtroId} x="-20%" y="0" width="140%" height="100%">
            <feGaussianBlur stdDeviation={`${blurX.toFixed(1)} 0`} />
          </filter>
        </svg>
      )}
      <div style={{ position: "absolute", inset: 0, ...estilo, ...(blurX > 0.5 ? { filter: `url(#${filtroId})` } : {}) }}>
        <ApoioConteudo p={p} cena={cena} />
      </div>
    </div>
  );
};

/** Fita zebrada do gancho (a mesma dos Reels de Paris e da Disney). */
const Fita: React.FC<{ t: number; faixas: { em: number; y: number; giro: number; lado: "esq" | "dir" }[] }> = ({ t, faixas }) => (
  <>
    {faixas.map((f, i) => {
      const e = easeInOut((t - f.em) / 0.32);
      if (e <= 0) return null;
      const dx = (1 - e) * (f.lado === "esq" ? -1400 : 1400);
      const balanco = Math.sin((t - f.em) * 3.1 + i) * 0.6;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: -200,
            top: f.y,
            width: 1480,
            height: 74,
            translate: `${dx}px 0`,
            rotate: `${f.giro + balanco}deg`,
            background: `repeating-linear-gradient(-45deg, ${PALETA.vermelho} 0 46px, #F4F1EA 46px 92px)`,
            boxShadow: "0 14px 30px rgba(0,0,0,0.45)",
            borderTop: "2px solid rgba(255,255,255,0.35)",
            borderBottom: "2px solid rgba(0,0,0,0.25)",
          }}
        />
      );
    })}
  </>
);

/** Selo com o número da dica (como na Disney). */
const NumeroDica: React.FC<{ t: number; em: number; n: number }> = ({ t, em, n }) => {
  const e = pop((t - em) / 0.3);
  if (e <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 72,
        top: 290,
        width: 150,
        height: 150,
        borderRadius: 75,
        background: PALETA.ambar,
        boxShadow: "0 16px 40px rgba(0,0,0,0.55)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        font: `400 112px ${TITULO}`,
        color: PALETA.preto,
        scale: String(e),
        paddingTop: 4,
      }}
    >
      {n}
    </div>
  );
};

/** Letreiro grande sobre a imagem, linha a linha no tempo da fala; sem degradê, só a sombra das letras. */
const Letreiro: React.FC<{ linhas: NonNullable<Cena["letreiro"]>; t: number; x?: number; top?: number }> = ({ linhas, t, x = 72, top = 300 }) => (
  <div style={{ position: "absolute", left: x, right: 72, top, textShadow: SOMBRA_GANCHO }}>
    {linhas.map((l, i) => {
      const e = ease((t - l.em) / 0.18);
      return (
        <div key={i} style={{ overflow: "hidden", paddingTop: 30, marginTop: -30 }}>
          <div
            style={{
              font: `400 ${l.tam}px ${TITULO}`,
              lineHeight: 1.0,
              color: l.cor === "ambar" ? PALETA.ambar : l.cor === "vermelho" ? PALETA.vermelho : PALETA.branco,
              translate: `0 ${(1 - e) * 100}%`,
              opacity: e > 0 ? 1 : 0,
            }}
          >
            {l.texto}
          </div>
        </div>
      );
    })}
  </div>
);

/** Carimbo que bate na imagem na palavra (PAGO, GRÁTIS, CHEIO). */
const CarimboV: React.FC<{ c: Carimbo; t: number }> = ({ c, t }) => {
  const p = (t - c.em) / 0.22;
  if (p < 0) return null;
  const s = p < 1 ? 1.6 - 0.6 * ease(p) : 1;
  const cor = c.cor === "ambar" ? PALETA.ambar : PALETA.vermelho;
  return (
    <div
      style={{
        position: "absolute",
        left: c.x,
        top: c.y,
        translate: "-50% -50%",
        rotate: `${c.giro ?? -8}deg`,
        scale: String(s),
        opacity: clamp(p * 3),
        padding: "10px 30px 6px",
        border: `9px solid ${cor}`,
        borderRadius: 14,
        font: `400 ${c.tam ?? 120}px ${TITULO}`,
        lineHeight: 1,
        color: cor,
        textShadow: "0 4px 18px rgba(0,0,0,0.55)",
        boxShadow: "0 0 0 3px rgba(0,0,0,0.25), inset 0 0 0 3px rgba(0,0,0,0.15)",
        background: "rgba(11,10,9,0.18)",
        whiteSpace: "nowrap",
      }}
    >
      {c.texto}
    </div>
  );
};

/** Camadas por cima da imagem de apoio: fita do gancho, letreiro, número da dica e carimbos. */
const Sobreposicoes: React.FC<{ cena: Cena; t: number; split: boolean }> = ({ cena, t, split }) => {
  const m = cena.marcos ?? {};
  return (
    <>
      {cena.fita && <Fita t={t} faixas={cena.fita} />}
      {cena.letreiro && <Letreiro linhas={cena.letreiro} t={t} x={cena.numero !== undefined ? 250 : 72} top={split ? 300 : 360} />}
      {cena.numero !== undefined && <NumeroDica t={t} em={m.numero ?? 0} n={cena.numero} />}
      {cena.carimbos?.map((c, i) => <CarimboV key={i} c={c} t={t} />)}
      {cena.credito && (
        <div
          style={{
            position: "absolute",
            right: 24,
            bottom: split ? 70 : 560,
            font: `700 22px ${TEXTO}`,
            color: "rgba(255,255,255,0.85)",
            textShadow: "0 1px 3px rgba(0,0,0,0.9)",
          }}
        >
          {cena.credito}
        </div>
      )}
    </>
  );
};

/** Imagem de apoio da cena (acima do Diego na tela dividida ou em tela cheia). Sem grade, grão ou degradê. */
const ApoioConteudo: React.FC<{ p: PropsFlorenca; cena: Cena }> = ({ p, cena }) => {
  const t = useCurrentFrame() / p.fps;
  const dur = (cena.fim_q - cena.ini_q) / p.fps;
  const split = cena.layout === "split";
  const h = split ? p.costura : p.altura;
  let conteudo: React.ReactNode = null;
  if (cena.tipo === "broll" && cena.arquivo) {
    const z = cena.kb ? lerp(t, 0, dur, cena.kb[0], cena.kb[1], (x) => x) : 1;
    conteudo = (
      <div style={{ width: p.largura, height: h, scale: String(z), transformOrigin: cena.kbOrigem ? `${cena.kbOrigem[0] * 100}% ${cena.kbOrigem[1] * 100}%` : undefined }}>
        <Video src={staticFile(cena.arquivo)} muted style={{ width: p.largura, height: h }} />
      </div>
    );
  } else if (cena.tipo === "foto" && cena.foto) {
    conteudo = <Foto src={p.imagens[cena.foto].arquivo} w={p.largura} h={h} t={t} dur={dur} kb={cena.kb} foco={cena.foco} focoFim={cena.foco_fim} />;
  } else if (cena.tipo === "anim") {
    const m = cena.marcos ?? {};
    const d = cena.dados ?? {};
    const fundo = cena.fundo ? p.imagens[cena.fundo].arquivo : undefined;
    const linhas = d.linhas ?? [];
    conteudo = (
      <>
        {cena.anim === "print" && d.print && (
          <PrintCai
            t={t}
            src={p.imagens[d.print].arquivo}
            w0={d.w0 ?? 1}
            h0={d.h0 ?? 1}
            W={d.W ?? 600}
            x={d.x ?? 60}
            y={d.y ?? 300}
            marcas={d.marcas ?? []}
            linhas={linhas}
            colX={d.colX ?? 676}
            colY={d.colY ?? 300}
            colW={d.colW ?? 360}
            fundo={fundo}
          />
        )}
        {cena.anim === "moradores" && <Moradores t={t} marcos={m} fundo={fundo} linhas={linhas} />}
        {cena.anim === "gato3" && <Gato3 t={t} marcos={m} fundo={fundo} linhas={linhas} />}
        {cena.anim === "relogio" && <Relogio t={t} marcos={m} fundo={fundo} linhas={linhas} de={d.de ?? [10, 15]} para={d.para} semHora={d.semHora} />}
        {cena.anim === "mapa" && <Mapa t={t} marcos={m} fundo={fundo} linhas={linhas} pinos={d.pinos} />}
        {cena.anim === "mapa_real" && d.mapa && <MapaReal t={t} marcos={m} src={p.imagens[d.mapa].arquivo} estacao={d.estacao} cheia={cena.layout === "full"} />}
        {cena.anim === "transporte" && <Transporte t={t} marcos={m} fundo={fundo} linhas={linhas} />}
        {cena.anim === "ouro" && <DicaOuro t={t} marcos={m} fundo={fundo} linhas={linhas} />}
        {cena.anim === "mercado" && <Mercado t={t} marcos={m} fundo={fundo} linhas={linhas} />}
      </>
    );
  }
  if (!conteudo) return null;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: p.largura, height: h, overflow: "hidden", background: PALETA.preto }}>
      {conteudo}
      <Sobreposicoes cena={cena} t={t} split={split} />
    </div>
  );
};

/** Legenda que acende com a voz: o grupo (1 a 4 palavras) aparece branco e cada palavra fica âmbar quando é dita. */
const Legenda: React.FC<{ p: PropsFlorenca; tS: number; cena: Cena }> = ({ p, tS, cena }) => {
  const g = p.legendas.find((x) => tS >= x.ini && tS < x.fim);
  if (!g) return null;
  const y = posicaoFala(cena) === "baixo" ? p.costura : 1320;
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
        padding: "0 90px",
        font: `800 66px ${TEXTO}`,
        lineHeight: 1.1,
        color: PALETA.branco,
        textShadow: SOMBRA_TEXTO,
        scale: String(0.94 + 0.06 * e),
        opacity: e,
        whiteSpace: "nowrap",
      }}
    >
      {g.palavras.map((w, i) => {
        const k = ease((tS - w.ini + 0.02) / 0.08); // acende em 80 ms, no início da palavra
        const atual = tS >= w.ini && tS < w.fim;
        return (
          <React.Fragment key={i}>
            {i > 0 && " "}
            <span style={{ color: brancoParaAmbar(k), display: "inline-block", translate: `0 ${atual ? -3 : 0}px` }}>{w.texto}</span>
          </React.Fragment>
        );
      })}
    </div>
  );
};

/** Gancho: a 1ª frase falada em letras garrafais na metade de cima; cada linha entra quando é dita. */
const Gancho: React.FC<{ p: PropsFlorenca; tS: number }> = ({ p, tS }) => {
  if (!p.gancho.length || tS >= p.fimGancho) return null;
  const bloco = [...p.gancho].reverse().find((b) => tS >= b.ini) ?? p.gancho[0];
  const cor = (c: string) => (c === "ambar" ? PALETA.ambar : c === "vermelho" ? PALETA.vermelho : PALETA.branco);
  return (
    <div style={{ position: "absolute", left: 72, right: 72, top: p.ganchoTopo, textShadow: SOMBRA_GANCHO }}>
      {bloco.linhas.map((l, k) => {
        const ini = bloco.tempos[k];
        const e = ini <= 0 ? 1 : ease((tS - ini) / 0.16);
        return (
          <div
            key={`${bloco.ini}-${k}`}
            style={{ font: `400 ${bloco.tamanhos[k]}px ${TITULO}`, lineHeight: 1.02, color: cor(bloco.cores[k]), opacity: e, translate: `0 ${(1 - e) * 24}px` }}
          >
            {l}
          </div>
        );
      })}
    </div>
  );
};

/** Palavra-chave em dupla tipografia (sans pesada + serifa itálica) sobre o Diego em tela cheia; sem degradê. */
const PalavraChave: React.FC<{ p: PropsFlorenca; tS: number }> = ({ p, tS }) => {
  const c = p.chaves.find((k) => tS >= k.ini - 0.01 && tS < k.fim);
  if (!c) return null;
  const sai = 1 - ease((tS - (c.fim - 0.15)) / 0.15);
  return (
    <div style={{ position: "absolute", left: 72, right: 72, top: 1150, textShadow: SOMBRA_TEXTO, opacity: sai }}>
      {c.linhas.map((l, i) => {
        const e = ease((tS - (c.tempos[i] ?? c.ini)) / 0.18);
        if (l.estilo === "rotulo")
          return (
            <div key={i} style={{ font: `700 42px ${TEXTO}`, letterSpacing: "0.34em", color: PALETA.ambar, marginTop: 10, opacity: e, translate: `0 ${(1 - e) * 16}px` }}>
              {l.texto}
            </div>
          );
        return (
          <div
            key={i}
            style={{
              font: l.estilo === "titulo" ? `400 104px ${TITULO}` : `italic 700 132px ${SERIFA}`,
              lineHeight: l.estilo === "titulo" ? 1.0 : 0.95,
              color: l.estilo === "titulo" ? PALETA.branco : PALETA.ambar,
              textTransform: l.estilo === "titulo" ? "uppercase" : undefined,
              opacity: e,
              translate: `0 ${(1 - e) * 26}px`,
            }}
          >
            {l.texto}
          </div>
        );
      })}
    </div>
  );
};

export const ReelFlorenca: React.FC<PropsFlorenca> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!p.cenas.length) return <AbsoluteFill style={{ background: PALETA.preto }} />;
  const tS = q / fps;
  const cena = p.cenas.find((c) => q >= c.ini_q && q < c.fim_q) ?? p.cenas[p.cenas.length - 1];
  const split = cena.layout === "split" && cena.tipo !== "fala";
  const ctaQ = Math.round(p.cta.ini * fps);
  return (
    <AbsoluteFill style={{ background: PALETA.preto }}>
      <Fala p={p} cena={cena} tS={tS} />
      {p.cenas
        .filter((c) => c.tipo !== "fala")
        .map((c) => (
          <Sequence key={c.id} from={c.ini_q} durationInFrames={c.fim_q - c.ini_q + (c.extra_q ?? 0)} premountFor={20} name={c.id}>
            <Apoio p={p} cena={c} />
          </Sequence>
        ))}
      <div style={{ position: "absolute", inset: 0, zIndex: 3 }}>
        {split && <div style={{ position: "absolute", left: 0, right: 0, top: p.costura - 3, height: 6, background: "rgba(0,0,0,0.55)" }} />}
        <Legenda p={p} tS={tS} cena={cena} />
        <PalavraChave p={p} tS={tS} />
        <Gancho p={p} tS={tS} />
        {/* CTA: único lugar do Reel com o DS V2 (placa de direção com verbo + módulo; Chegada; clack) */}
        <Sequence from={ctaQ} name="CTA (DS V2)">
          <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} modulo={p.cta.modulo} entrada={p.cta.entrada} />
          <Som nome="clack" em={p.cta.entrada + 280} relDb={p.mix.clack_db_rel} refLufs={p.mix.voz_lufs} />
        </Sequence>
      </div>
      <Audio src={staticFile("voz.wav")} />
      {p.sfx && <Audio src={staticFile("sfx.wav")} />}
    </AbsoluteFill>
  );
};
