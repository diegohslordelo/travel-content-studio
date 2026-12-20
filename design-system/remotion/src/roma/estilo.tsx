/**
 * Reel "Roma não quer você lá" (reels/roma-nao-quer-voce/), copiado do Reel de Florença: a mesma linguagem do formato tela dividida
 * dos Reels de Paris e da Disney (Anton + Inter, destaque âmbar #E0AE5C, serifa itálica na palavra-chave), copiada sem
 * mudar valor. O DS V2 só entra no CTA final (CLAUDE.md, 6); estas fontes e cores NÃO são do DS.
 * Padrão de edição de 19/11/2026: sem grade de cor, sem grão e sem degradê sobre a imagem; a sombra das letras fica.
 */
import React from "react";
import { loadFont } from "@remotion/fonts";
import anton from "@fontsource/anton/files/anton-latin-400-normal.woff2";
import inter700 from "@fontsource/inter/files/inter-latin-700-normal.woff2";
import inter800 from "@fontsource/inter/files/inter-latin-800-normal.woff2";
import cormorant from "@fontsource/cormorant-garamond/files/cormorant-garamond-latin-700-italic.woff2";

export const PALETA = {
  branco: "#FFFFFF",
  papel: "#ECE5D8", // traço das ilustrações
  preto: "#0B0A09",
  fundo: "#14120F", // base das animações (a imagem de fundo fica por cima, em opacidade)
  ambar: "#E0AE5C", // destaque das legendas e das animações
  vermelho: "#D63A2F", // fita zebrada do gancho e carimbos
} as const;

export const TITULO = "Anton";
export const TEXTO = "Inter";
export const SERIFA = "Cormorant Garamond";

let carregadas: Promise<unknown> | null = null;
export const carregarFontesRoma = () => {
  if (!carregadas) {
    carregadas = Promise.all([
      loadFont({ family: TITULO, url: anton, weight: "400", display: "block" }),
      loadFont({ family: TEXTO, url: inter700, weight: "700", display: "block" }),
      loadFont({ family: TEXTO, url: inter800, weight: "800", display: "block" }),
      loadFont({ family: SERIFA, url: cormorant, weight: "700", style: "italic", display: "block" }),
    ]);
  }
  return carregadas;
};

/** Sombra só nas letras (sem caixa, sem degradê na base da tela): é o que garante a leitura (Diego, 19/11/2026). */
export const SOMBRA_TEXTO =
  "0 2px 3px rgba(0,0,0,0.75), 0 3px 0 rgba(0,0,0,0.35), 0 4px 22px rgba(0,0,0,0.9), 0 0 40px rgba(0,0,0,0.45)";
export const SOMBRA_GANCHO =
  "0 3px 6px rgba(0,0,0,0.6), 0 6px 40px rgba(0,0,0,0.65), 0 0 80px rgba(0,0,0,0.35)";

export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const ease = (p: number) => 1 - Math.pow(1 - clamp(p), 3);
export const easeInOut = (p: number) => {
  const x = clamp(p);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const lerp = (
  t: number,
  t0: number,
  t1: number,
  v0: number,
  v1: number,
  curva: (p: number) => number = ease,
) => v0 + (v1 - v0) * curva((t - t0) / (t1 - t0));

/** Mistura branco → âmbar (a palavra da legenda acende quando é dita). */
export const brancoParaAmbar = (k: number) => {
  const a = [255, 255, 255];
  const b = [0xe0, 0xae, 0x5c];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * clamp(k))).join(",")})`;
};

export const Nada: React.FC = () => null;
