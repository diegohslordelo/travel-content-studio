/**
 * Reel "Quanto custa Barcelona" (reels/barcelona-custo/): linguagem visual dos Reels do perfil nos formatos do Trello
 * (docs/FORMATOS_REELS.md), sem mudança de valor: Anton no gancho, Inter 800 nas legendas, âmbar #E0AE5C.
 * Sem grade de cor e sem grão nos vídeos (CLAUDE.md, 12). O DS V2 entra no CTA final e, por pedido do Diego
 * (03/12/2026), no placar de dinheiro da versão com placar; estas fontes e cores NÃO são do DS (CLAUDE.md, 6).
 * Mapas: cores naturais de mapa dos tokens (color.map), as mesmas do mapa do vídeo longo (DS V2, 5.4).
 */
import { loadFont } from "@remotion/fonts";
import anton from "@fontsource/anton/files/anton-latin-400-normal.woff2";
import inter800 from "@fontsource/inter/files/inter-latin-800-normal.woff2";
import { COR as DS } from "../ds/tokens";

export const COR = {
  branco: "#FFFFFF",
  preto: "#0B0A09",
  ambar: "#E0AE5C", // destaque das legendas do formato (FORMATOS_REELS.md, 6)
} as const;

export const MAPA = {
  terra: DS.mapaTerra,
  agua: DS.mapaAgua,
  parque: DS.mapaParque,
  rua: DS.mapaRua,
  contorno: DS.mapaRuaContorno,
  avenida: DS.mapaVia,
} as const;

export const TITULO = "Anton";
export const TEXTO = "Inter";

let carregadas: Promise<unknown> | null = null;
export const carregarFontesBarcelona = () => {
  if (!carregadas) {
    carregadas = Promise.all([
      loadFont({ family: TITULO, url: anton, weight: "400", display: "block" }),
      loadFont({ family: TEXTO, url: inter800, weight: "800", display: "block" }),
    ]);
  }
  return carregadas;
};

export const clamp01 = (p: number) => Math.min(1, Math.max(0, p));
export const ease = (p: number) => 1 - Math.pow(1 - clamp01(p), 3);
export const easeIn = (p: number) => Math.pow(clamp01(p), 3);
export const easeInOut = (p: number) => {
  const x = clamp01(p);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
/** Entrada com leve passada do ponto (pins e etiquetas do mapa). */
export const easeBack = (p: number) => {
  const x = clamp01(p);
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};
export const lerp = (t: number, t0: number, t1: number, v0: number, v1: number, curva: (p: number) => number = ease) =>
  v0 + (v1 - v0) * curva((t - t0) / (t1 - t0));
