/**
 * Reel do Muse (reels/muse-gestor/): fontes do DS V2 em todo o Reel, por decisão do Diego para este Reel (15/12/2026:
 * "use as fontes que a gente já usava antigamente… do nosso design system"): Barlow Condensed nos títulos (TIPO.h1, h2,
 * display) e Barlow 700 na legenda (TIPO.caption). As fontes já são carregadas por carregarFontes() (Root.tsx).
 * Sem contorno nas letras: só a sombra de texto do DS. Título e logo entram sobre o véu do DS (grafite 63%, opacity.op-scrim).
 * O âmbar do destaque continua o do formato (FORMATOS_REELS.md, 6). Sem grade de cor, grão ou degradê nas imagens (CLAUDE.md, 12).
 */
import { FONTE, TIPO } from "../ds/tokens";

export const COR = {
  branco: "#FFFFFF",
  preto: "#0B0A09",
  ambar: "#E0AE5C", // destaque das legendas do formato (FORMATOS_REELS.md, 6)
} as const;

export const TITULO = FONTE.display; // Barlow Condensed
export const TEXTO = FONTE.texto; // Barlow
export { TIPO };

/** Sombra de texto do DS V2 (Legendas, 3.1), a mesma das legendas dos Reels do DS. Sem contorno (pedido do Diego, 15/12/2026). */
export const SOMBRA_TEXTO = "0 2px 0 rgba(0,0,0,.35), 0 0 24px rgba(0,0,0,.45)";
/** Legenda sobre o app claro (produto em tela cheia), onde não há véu: a sombra do DS com um halo escuro mais denso e
 * difuso, para a letra branca se ler no bege. Continua sendo sombra, sem linha de contorno. */
export const SOMBRA_LEGENDA_CLARO = "0 2px 0 rgba(0,0,0,.35), 0 0 3px rgba(0,0,0,.55), 0 0 10px rgba(0,0,0,.55), 0 0 24px rgba(0,0,0,.45)";

export const clamp01 = (p: number) => Math.min(1, Math.max(0, p));
export const ease = (p: number) => 1 - Math.pow(1 - clamp01(p), 3);
export const easeInOut = (p: number) => {
  const x = clamp01(p);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const lerp = (t: number, t0: number, t1: number, v0: number, v1: number, curva: (p: number) => number = ease) =>
  v0 + (v1 - v0) * curva((t - t0) / (t1 - t0));
