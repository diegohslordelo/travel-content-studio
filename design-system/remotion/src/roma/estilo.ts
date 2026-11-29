/**
 * Reel "Não vá pra Roma sem saber disso" (reels/roma-dicas/): linguagem visual dos Reels do perfil nos formatos do Trello
 * (docs/FORMATOS_REELS.md), sem mudança de valor: Anton no gancho e nos títulos, Inter 800 nas legendas, âmbar #E0AE5C
 * (o "amarelo mostarda" do pedido do Diego); nas animações, fundo #14120F, traço #ECE5D8 e destaque âmbar (FORMATOS_REELS.md, 5.4).
 * Sem grade de cor e sem grão nas imagens (CLAUDE.md, 12). O DS V2 só entra no CTA final; estas fontes e cores NÃO são do DS (CLAUDE.md, 6).
 */
import { loadFont } from "@remotion/fonts";
import anton from "@fontsource/anton/files/anton-latin-400-normal.woff2";
import inter800 from "@fontsource/inter/files/inter-latin-800-normal.woff2";

export const COR = {
  branco: "#FFFFFF",
  preto: "#0B0A09",
  ambar: "#E0AE5C", // destaque das legendas do formato (FORMATOS_REELS.md, 6)
  fundo: "#14120F", // fundo das animações (FORMATOS_REELS.md, 5.4)
  traco: "#ECE5D8", // traço das animações (FORMATOS_REELS.md, 5.4)
} as const;

export const TITULO = "Anton";
export const TEXTO = "Inter";

let carregadas: Promise<unknown> | null = null;
export const carregarFontesRoma = () => {
  if (!carregadas) {
    carregadas = Promise.all([
      loadFont({ family: TITULO, url: anton, weight: "400", display: "block" }),
      loadFont({ family: TEXTO, url: inter800, weight: "800", display: "block" }),
    ]);
  }
  return carregadas;
};

/** Sombra das letras (fica: sem ela não dá para ler, CLAUDE.md, 12). Nada escurece a tela atrás do texto. */
export const SOMBRA_LETRA = "0 2px 3px rgba(0,0,0,0.75), 0 3px 0 rgba(0,0,0,0.35), 0 4px 22px rgba(0,0,0,0.9), 0 0 40px rgba(0,0,0,0.45)";
export const SOMBRA_TITULO = "0 3px 6px rgba(0,0,0,0.6), 0 6px 40px rgba(0,0,0,0.65), 0 0 80px rgba(0,0,0,0.35)";
export const SOMBRA_OBJETO = "0 18px 40px rgba(0,0,0,0.45), 0 4px 10px rgba(0,0,0,0.3)";

export const clamp01 = (p: number) => Math.min(1, Math.max(0, p));
export const ease = (p: number) => 1 - Math.pow(1 - clamp01(p), 3);
export const easeIn = (p: number) => Math.pow(clamp01(p), 3);
export const easeInOut = (p: number) => {
  const x = clamp01(p);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
/** Saída com leve passagem do ponto (≤ 6%), para objeto que "cai" e assenta. */
export const easeBack = (p: number) => {
  const x = clamp01(p);
  const c1 = 1.2;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};
export const lerp = (t: number, t0: number, t1: number, v0: number, v1: number, curva: (p: number) => number = ease) =>
  v0 + (v1 - v0) * curva((t - t0) / (t1 - t0));
