/**
 * Reel "Um dia na Bélgica" (reels/belgica-um-dia/) · Narrado (Trello, formato 04): a voz do Diego gravada no quarto sobre
 * as imagens da viagem (Bruxelas 15/03/2026, Bruges 16/03/2026). É o ReelDisney (mesma linguagem do padrão de edição de
 * 19/11/2026: tela cheia, legenda que acende com a voz, gancho em Anton, DS V2 só no CTA) com uma camada a mais:
 * o marcador do passo a passo ("PASSO 1", "PASSO 2", "PASSO 3", "POR FIM"), que entra quando o Diego diz o passo e fica
 * até o seguinte. Linguagem do formato (Anton, branco com o número em âmbar, sombra nas letras), não do DS.
 */
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, useCurrentFrame, useVideoConfig } from "remotion";
import { PropsDisney, ReelDisney, propsVaziasDisney } from "../disney/ReelDisney";
import { COR, TITULO, ease } from "../disney/estilo";

type Passo = { texto: string; em: number; ate: number };
export type PropsBelgica = PropsDisney & { passos: Passo[] };

export const propsVaziasBelgica: PropsBelgica = { ...propsVaziasDisney, passos: [] };

export const metadadosBelgica: CalculateMetadataFunction<PropsBelgica> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
  fps: props.fps,
  width: props.largura,
  height: props.altura,
});

/** "PASSO 2": Anton 96 px em x 72, topo 300 (a altura do gancho); a última palavra em âmbar. Entra subindo 24 px em
 * 160 ms (a curva das linhas do gancho) e sai em 120 ms. */
const Marcador: React.FC<{ passos: Passo[]; tS: number }> = ({ passos, tS }) => {
  const m = passos.find((x) => tS >= x.em && tS < x.ate);
  if (!m) return null;
  const e = ease((tS - m.em) / 0.16);
  const sai = Math.min(1, Math.max(0, (m.ate - tS) / 0.12));
  const partes = m.texto.split(" ");
  const ultima = partes.pop();
  return (
    <div
      style={{
        position: "absolute",
        left: 72,
        top: 300,
        font: `400 96px ${TITULO}`,
        lineHeight: 1,
        color: COR.branco,
        opacity: e * sai,
        translate: `0 ${(1 - e) * 24}px`,
        textShadow: "0 3px 6px rgba(0,0,0,0.6), 0 6px 40px rgba(0,0,0,0.65), 0 0 80px rgba(0,0,0,0.35)",
        whiteSpace: "nowrap",
      }}
    >
      {partes.join(" ")} <span style={{ color: COR.ambar }}>{ultima}</span>
    </div>
  );
};

export const ReelBelgica: React.FC<PropsBelgica> = (p) => {
  const q = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <ReelDisney {...p} />
      <Marcador passos={p.passos ?? []} tS={q / fps} />
    </AbsoluteFill>
  );
};
