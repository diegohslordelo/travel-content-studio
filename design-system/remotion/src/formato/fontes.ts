/**
 * Fontes da linguagem do formato (docs/FORMATOS_REELS.md): Anton (gancho e números) e Inter (legenda).
 * Não são fontes do DS V2: valem do gancho até antes do CTA (decisão do Diego, 28/10/2026).
 * Pacotes @fontsource (OFL 1.1), sem rede no render.
 */
import { loadFont } from "@remotion/fonts";
import anton from "@fontsource/anton/files/anton-latin-400-normal.woff2";
import inter700 from "@fontsource/inter/files/inter-latin-700-normal.woff2";
import inter800 from "@fontsource/inter/files/inter-latin-800-normal.woff2";
import inter900 from "@fontsource/inter/files/inter-latin-900-normal.woff2";

const lista: { family: string; url: string; weight: string }[] = [
  { family: "Anton", url: anton, weight: "400" },
  { family: "Inter", url: inter700, weight: "700" },
  { family: "Inter", url: inter800, weight: "800" },
  { family: "Inter", url: inter900, weight: "900" },
];

let carregadas: Promise<unknown> | null = null;

export const carregarFontesFormato = () => {
  if (!carregadas) {
    carregadas = Promise.all(lista.map((f) => loadFont({ family: f.family, url: f.url, weight: f.weight, style: "normal", display: "block" })));
  }
  return carregadas;
};

/** Cores da linguagem do formato (FORMATOS_REELS.md, 5.4 e 6). Não são cores do DS. */
export const FMT = {
  fundo: "#14120F",
  traco: "#ECE5D8",
  destaque: "#E0AE5C",
  painel: "#1E1B17",
} as const;

/** Contorno escuro nas letras (fica, CLAUDE.md 12): 8 sombras duras + 1 difusa. Sem caixa nem degradê atrás. */
export const contorno = (px: number, difusa = 22): string =>
  [
    [px, 0],
    [-px, 0],
    [0, px],
    [0, -px],
    [px, px],
    [-px, px],
    [px, -px],
    [-px, -px],
  ]
    .map(([x, y]) => `${x}px ${y}px 0 rgba(0,0,0,0.55)`)
    .concat([`0 4px ${difusa}px rgba(0,0,0,0.85)`])
    .join(", ");
