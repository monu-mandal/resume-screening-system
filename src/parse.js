import { unzipSync, strFromU8 } from "fflate";

async function docx(bytes) {
  const name = "word/document.xml";
  const xml = unzipSync(bytes, {
    filter: (entry) => {
      if (entry.name !== name) return false;
      if (entry.originalSize > 4000000) throw Error();
      return true;
    },
  })[name];
  if (!xml || xml.length > 4000000) throw Error();
  const raw = strFromU8(xml);
  if (/<!DOCTYPE/i.test(raw)) throw Error();
  const doc = new DOMParser().parseFromString(raw, "application/xml");
  if (doc.querySelector("parsererror")) throw Error();
  return [...doc.getElementsByTagNameNS("*", "p")]
    .map((p) =>
      [...p.getElementsByTagNameNS("*", "t")]
        .map((t) => t.textContent)
        .join(""),
    )
    .join("\n");
}
async function pdf(data, notify) {
  const lib = await import("pdfjs-dist");
  const base = new URL("./runtime/", document.baseURI).href;
  lib.GlobalWorkerOptions.workerSrc = base + "pdf.worker.min.mjs";
  const task = lib.getDocument({
    data,
    standardFontDataUrl: base + "standard_fonts/",
    cMapUrl: base + "cmaps/",
    cMapPacked: true,
    wasmUrl: base + "wasm/",
    isEvalSupported: false,
    maxImageSize: 16000000,
  });
  let worker;
  try {
    const doc = await task.promise;
    if (doc.numPages > 12) throw RangeError("Use a PDF with up to 12 pages.");
    const pages = [];
    for (let i = 1; i <= doc.numPages; i++) {
      const page = await doc.getPage(i);
      const content = await page.getTextContent();
      let text = content.items
        .map((t) => (t.str || "") + (t.hasEOL ? "\n" : " "))
        .join("")
        .trim();
      if (!text) {
        notify(
          "Reading scanned page " +
            i +
            " of " +
            doc.numPages +
            " with English OCR…",
        );
        if (!worker) {
          const { createWorker } = await import("tesseract.js");
          worker = await createWorker("eng", 1, {
            workerPath: base + "worker.min.js",
            corePath: base + "tesseract-core-lstm.wasm.js",
            langPath: base.slice(0, -1),
            workerBlobURL: false,
            cacheMethod: "none",
            errorHandler: () => {},
          });
        }
        const size = page.getViewport({ scale: 1 });
        const viewport = page.getViewport({
          scale: Math.min(2.5, 2200 / Math.max(size.width, size.height)),
        });
        const canvas = document.createElement("canvas");
        canvas.width = viewport.width;
        canvas.height = viewport.height;
        await page.render({
          canvas,
          canvasContext: canvas.getContext("2d"),
          viewport,
        }).promise;
        text = (await worker.recognize(canvas)).data.text;
      }
      pages.push(text);
      page.cleanup();
    }
    return pages.join("\n");
  } finally {
    worker?.terminate();
    await task.destroy();
  }
}
export async function parse(file, notify) {
  if (file.size > 5 * 1024 ** 2) throw Error("Choose a file under 5 MB.");
  const ext = file.name.split(".").pop().toLowerCase();
  if (!["txt", "docx", "pdf"].includes(ext))
    throw Error("Choose a PDF, DOCX or TXT file.");
  let text;
  try {
    const data = new Uint8Array(await file.arrayBuffer());
    if (ext === "pdf" && strFromU8(data.slice(0, 5)) !== "%PDF-") throw Error();
    text =
      ext === "pdf"
        ? await pdf(data, notify)
        : ext === "docx"
          ? await docx(data)
          : new TextDecoder("utf-8", { fatal: true }).decode(data);
    if (text.includes("\0")) throw Error();
  } catch (e) {
    if (e instanceof RangeError && e.message.startsWith("Use a PDF")) throw e;
    throw Error(
      "Cannot read this file. Check for damage or password protection, or paste the text.",
    );
  }
  if (!text.trim())
    throw Error("No readable text found. Paste your resume instead.");
  if (text.length > 60000)
    throw Error("Please shorten your resume to 60,000 characters.");
  return text.trim();
}
