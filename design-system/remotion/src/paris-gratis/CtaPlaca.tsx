/**
 * CTA do Reel "Tudo que fizemos de graça em Paris em um dia" (reels/paris-gratis).
 * Só a placa do DS V2 (rótulo + destino + módulo de seta, posição fixa do DS), com Chegada e clack, sobre fundo
 * transparente: o Reel é HDR (HLG 10 bits) e a placa é composta sobre o plano de fundo no ffmpeg (scripts/reel.py).
 * Mesma placa do CTA do Reel de Florença (src/florenca, branch claude/hopeful-cray-bw452s): DS só no CTA (CLAUDE.md, 6).
 */
import React from "react";
import { AbsoluteFill, CalculateMetadataFunction } from "remotion";
import { Placa, Modulo } from "../ds/Placa";
import { Som } from "../ds/Som";

export type PropsCtaPlaca = {
  quadros: number;
  rotulo: string;
  destino: string;
  modulo: Modulo;
  /** ms da Chegada. */
  entrada: number;
  /** Clack: dB relativo à referência e referência em LUFS (sem voz no Reel: a mesma referência da Florença, −16). */
  clackDbRel: number;
  refLufs: number;
};

export const propsCtaPlaca: PropsCtaPlaca = {
  quadros: 90,
  rotulo: "SALVA PRA VIAGEM",
  destino: "PRIMEIRO DIA",
  modulo: "seta",
  entrada: 0,
  clackDbRel: -6,
  refLufs: -16,
};

export const metadadosCtaPlaca: CalculateMetadataFunction<PropsCtaPlaca> = ({ props }) => ({
  durationInFrames: Math.max(1, props.quadros),
});

export const CtaPlaca: React.FC<PropsCtaPlaca> = (p) => (
  <AbsoluteFill style={{ background: "transparent" }}>
    <Placa rotulo={p.rotulo} destino={p.destino} modulo={p.modulo} entrada={p.entrada} />
    <Som nome="clack" em={p.entrada + 280} relDb={p.clackDbRel} refLufs={p.refLufs} />
  </AbsoluteFill>
);
