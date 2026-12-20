import { defineConfig } from "vite";
import { cpSync, mkdirSync } from "node:fs";
export default defineConfig(({ mode }) => {
  const demo = mode === "standalone";
  if (!demo) {
    mkdirSync("public/runtime", { recursive: true });
    for (const source of [
      "pdfjs-dist/build/pdf.worker.min.mjs",
      "pdfjs-dist/standard_fonts",
      "pdfjs-dist/cmaps",
      "pdfjs-dist/wasm",
      "tesseract.js/dist/worker.min.js",
      "tesseract.js-core/tesseract-core-lstm.wasm.js",
      "@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz",
    ]) {
      cpSync(
        "node_modules/" + source,
        "public/runtime/" + source.split("/").pop(),
        { recursive: true },
      );
    }
  }
  return {
    base: "./",
    server: {
      fs: { allow: [".", "../data"] },
      proxy: { "/api": "http://127.0.0.1:8000" },
    },
    preview: { proxy: { "/api": "http://127.0.0.1:8000" } },
    publicDir: demo ? false : "public",
    build: {
      rollupOptions: demo ? { output: { codeSplitting: false } } : {},
      outDir: demo ? ".demo" : "dist",
      assetsInlineLimit: demo ? 500000 : 4096,
      chunkSizeWarningLimit: 1500,
    },
  };
});
