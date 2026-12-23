/**
 * Reel "Não confie em uma conexão curta na Europa" (reels/ees-fila/rev1): só a camada de texto, com fundo transparente.
 * Gancho e legenda são os do Reel de Amsterdam (src/amsterdam, branch claude/charming-fermat-fc68co). A imagem HLG do
 * iPhone é montada em 10 bits pelo scripts/reel.py, sem conversão de cor. DS V2 só no CTA (placa).
 */
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Sequence, useCurrentFrame } from "remotion";
import { Placa } from "../ds/Placa";
import { PALETA, SOMBRA_GANCHO, SOMBRA_TEXTO, TEXTO, TITULO, brancoParaAmbar, corDe, ease, folgaAcento } from "./estilo";

type Grupo = { palavras: { texto: string; ini: number; fim: number }[]; ini: number; fim: number };
export type PropsEes = {
  quadros: number;
  gancho: { texto: string; tam: number; cor?: string; em: number }[];
  ganchoTopo: number;
  fimGancho: number;
  legendas: Grupo[];
  cta: { ini_q: number; rotulo: string; destino: string };
};
export const propsVaziasEes: PropsEes = { quadros: 30, gancho: [], ganchoTopo: 290, fimGancho: 0, legendas: [], cta: { ini_q: 0, rotulo: "", destino: "" } };
export const metadadosEes: CalculateMetadataFunction<PropsEes> = ({ props }) => ({ durationInFrames: Math.max(1, props.quadros) });

const Legenda: React.FC<{ grupos: Grupo[]; t: number }> = ({ grupos, t }) => {
  const g = grupos.find((x) => t >= x.ini && t < x.fim);
  if (!g) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: 1180, // no peito (camisa preta), acima das mãos; o modelo usa 1320
        translate: "0 -50%",
        textAlign: "center",
        font: `800 66px ${TEXTO}`,
        lineHeight: 1.1,
        textShadow: SOMBRA_TEXTO,
        whiteSpace: "nowrap",
      }}
    >
      {g.palavras.map((w, i) => (
        <React.Fragment key={i}>
          {i > 0 && " "}
          <span style={{ color: brancoParaAmbar(ease((t - w.ini + 0.02) / 0.08)) }}>{w.texto}</span>
        </React.Fragment>
      ))}
    </div>
  );
};

export const ReelEes: React.FC<PropsEes> = (p) => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill style={{ color: PALETA.branco }}>
      <Legenda grupos={p.legendas} t={t} />
      {t < p.fimGancho && (
        <div style={{ position: "absolute", left: 72, right: 72, top: p.ganchoTopo, textShadow: SOMBRA_GANCHO }}>
          {p.gancho.map((l, k) => {
            const e = l.em <= 0 ? 1 : ease((t - l.em) / 0.16);
            return (
              <div
                key={k}
                style={{
                  font: `400 ${l.tam}px ${TITULO}`,
                  lineHeight: 1.06,
                  marginTop: folgaAcento(l.texto, l.tam, k),
                  whiteSpace: "nowrap",
                  color: corDe(l.cor),
                  opacity: e,
                  translate: `0 ${(1 - e) * 24}px`,
                }}
              >
                {l.texto}
              </div>
            );
          })}
        </div>
      )}
      <Sequence from={p.cta.ini_q} name="CTA (DS V2)">
        <Placa rotulo={p.cta.rotulo} destino={p.cta.destino} modulo="seta" entrada={0} />
      </Sequence>
    </AbsoluteFill>
  );
};
