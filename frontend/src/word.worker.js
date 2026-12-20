// Word 97–2003 binary (.doc). Read the main story only, using the FIB
// and CLX piece table. Never interpret macros, links or embedded objects.
/* global CFB */

function extract(data) {
  const file = CFB.read(data, { type: "array" });
  const stream = (name) => new Uint8Array(CFB.find(file, name).content);
  const word = stream("WordDocument");
  const fib = new DataView(word.buffer);
  const flags = fib.getUint16(10, true);
  if (
    fib.getUint16(0, true) !== 0xa5ec ||
    fib.getUint16(2, true) < 0xc1 ||
    flags & 0x8100
  )
    throw Error();
  const table = stream(flags & 0x200 ? "1Table" : "0Table");
  const clx = new DataView(
    table.buffer,
    fib.getUint32(418, true),
    fib.getUint32(422, true),
  );
  const end = fib.getUint32(76, true);
  if (end > 60001) throw Error();
  let pos = 0;
  while (clx.getUint8(pos) === 1) pos += 3 + clx.getUint16(pos + 1, true);
  if (clx.getUint8(pos) !== 2) throw Error();
  const count = (clx.getUint32(pos + 1, true) - 4) / 12;
  pos += 5;
  if (
    !Number.isInteger(count) ||
    count < 1 ||
    pos + 12 * count + 4 > clx.byteLength
  )
    throw Error();
  const chars = (i) => clx.getUint32(pos + 4 * i, true);
  if (chars(0) !== 0 || chars(count) < end) throw Error();
  const ansi = new TextDecoder("windows-1252"),
    unicode = new TextDecoder("utf-16le");
  let text = "";
  for (let i = 0; i < count && chars(i) < end; i++) {
    const n = Math.min(chars(i + 1), end) - chars(i);
    const fc = clx.getUint32(pos + 4 * (count + 1) + 8 * i + 2, true);
    const compressed = !!(fc & 0x40000000);
    const start = (fc & 0x3fffffff) / (compressed ? 2 : 1);
    const stop = start + n * (compressed ? 1 : 2);
    if (n < 0 || stop > word.length) throw Error();
    text += (compressed ? ansi : unicode).decode(word.subarray(start, stop));
  }
  // Keep displayed field results, dropping instructions and Word markers.
  return text
    .replace(/\x13[^\x13-\x15]*[\x14\x15]/g, "")
    .replace(/[\r\x07\x0b\x0c]/g, "\n")
    .replace(/[\x01-\x06\x08\x0e-\x1f]/g, "");
}
self.onmessage = ({ data }) => {
  try {
    self.postMessage(extract(data));
  } catch {
    self.postMessage(null);
  }
};
