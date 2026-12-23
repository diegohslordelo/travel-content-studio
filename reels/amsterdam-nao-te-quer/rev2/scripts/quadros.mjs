// Quadros de conferência (sem renderizar o vídeo): node scripts/quadros.mjs <pasta de saída> <escala> [s1 s2 ...]
// Sem tempos, tira 1 quadro perto do fim de cada cena (quando todo o texto já entrou). Roda de dentro de rev1/.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
const rm = path.resolve("../../../design-system/remotion");
const req = createRequire(path.join(rm, "package.json"));
const { bundle } = req("@remotion/bundler");
const { renderStill, selectComposition, openBrowser } = req("@remotion/renderer");
const [saida, escala, ...ts] = process.argv.slice(2);
const pub = path.resolve("_tmp/public");
const inputProps = JSON.parse(fs.readFileSync(path.join(pub, "props.json"), "utf8"));
const qs = ts.length ? ts.map((t) => [t, Math.round(Number(t) * 30)]) : inputProps.cenas.map((c, i) => [`${String(i).padStart(2, "0")}_${c.id}`, c.fim_q - 5]);
fs.mkdirSync(saida, { recursive: true });
const cwd = process.cwd();
process.chdir(rm);
let cfg = {};
const serveUrl = await bundle({ entryPoint: path.join(rm, "src/index.ts"), publicDir: pub, ...cfg });
process.chdir(cwd);
const composition = await selectComposition({ serveUrl, id: "Amsterdam", inputProps });
const browser = await openBrowser("chrome", {});
let k = 0;
await Promise.all([0, 1, 2].map(async () => {
  while (k < qs.length) {
    const [nome, frame] = qs[k++];
    await renderStill({ serveUrl, composition, inputProps, frame, output: path.resolve(saida, `${nome}.jpg`), imageFormat: "jpeg", jpegQuality: 90, scale: Number(escala), puppeteerInstance: browser });
  }
}));
await browser.close({ silent: true });
