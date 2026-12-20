import rules from "../../data/rules.json" with { type: "json" };
const { families } = rules;
const stop = new Set(rules.stop),
  ignored = new Set(rules.ignored);
import roles from "../../data/skills_brain.json" with { type: "json" };

// Preserve punctuation inside technical terms without matching substrings.
const tokenize = (text) =>
  text.normalize("NFKC").match(/\.?[\p{L}\d]+(?:\.[\p{L}\d]+)*(?:\+\+|#)?/gu) ||
  [];
const key = (s) => tokenize(s).join(" ").toLowerCase();
const labels = new Map();
for (const [label, aliases] of Object.entries(families))
  for (const s of [label, ...aliases]) labels.set(key(s), label);

const index = new Map();
function add(term, label) {
  const tokens = key(term).split(" ");
  if (!tokens[0] || tokens.length > 15) return;
  let node = index;
  for (const token of tokens) {
    if (!node.has(token)) node.set(token, new Map());
    node = node.get(token);
  }
  node.label = label;
}
const canonical = (s) => labels.get(key(s)) || s[0].toUpperCase() + s.slice(1);
const occupations = Object.entries(roles).map(([title, skills]) => [
  title,
  new Set(skills.map(canonical)),
]);
for (const s of new Set(Object.values(roles).flat()))
  if (!ignored.has(s)) add(s, canonical(s));
for (const [s, label] of labels) add(s, label);
add("go", "Go");
export function extract(text) {
  const words = tokenize(text),
    skills = new Set();
  for (let i = 0; i < words.length; i++) {
    let node = index,
      best,
      end;
    for (let j = i; j < words.length; j++) {
      node = node.get(words[j].toLowerCase());
      if (!node) break;
      if (node.label) {
        best = node.label;
        end = j;
      }
    }
    if (best && (!["C", "R", "Go"].includes(best) || words[i] === best)) {
      skills.add(best);
      i = end;
    }
  }
  return [...skills].sort();
}
function counts(text) {
  const words = tokenize(text.toLowerCase()).filter(
    (s) => !stop.has(s) && !/^\d+$/.test(s),
  );
  const freq = new Map();
  for (const [i, w] of words.entries()) {
    freq.set(w, (freq.get(w) || 0) + 1);
    if (i) {
      const pair = words[i - 1] + " " + w;
      freq.set(pair, (freq.get(pair) || 0) + 1);
    }
  }
  return freq;
}
function cosine(a, b) {
  let dot = 0,
    x = 0,
    y = 0;
  for (const term of new Set([...a.keys(), ...b.keys()])) {
    const u = a.get(term) || 0,
      v = b.get(term) || 0;
    const idf = 1 + Math.log(3 / (1 + Number(u > 0) + Number(v > 0)));
    dot += u * v;
    x += (u * idf) ** 2;
    y += (v * idf) ** 2;
  }
  return x && y ? Math.min(1, dot / Math.sqrt(x * y)) : 0;
}
const pct = (x) => Math.round(x * 1000) / 10;
export function analyze(resume, job) {
  const a = counts(resume),
    b = counts(job),
    have = new Set(extract(resume)),
    need = extract(job);
  const fallback = !need.length;
  if (fallback)
    need.push(
      ...[...b]
        .filter(([k]) => !k.includes(" "))
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10)
        .map(([k]) => k),
    );
  if (!need.length || !a.size)
    throw Error(
      "Add more detail to both documents, including specific job skills.",
    );
  const found = (term) => (fallback ? a.has(term) : have.has(term));
  const matched = need.filter(found),
    missing = need.filter((s) => !found(s));
  const coverage = matched.length / need.length,
    similarity = cosine(a, b);
  let role = "",
    overlap = 0;
  for (const [title, set] of occupations) {
    let common = 0;
    for (const skill of set) if (have.has(skill)) common++;
    const ratio = common / Math.sqrt(have.size * set.size);
    if (common >= 4 && ratio >= 0.5 && ratio > overlap) {
      role = title;
      overlap = ratio;
    }
  }
  return {
    score: pct(0.6 * coverage + 0.4 * similarity),
    coverage: pct(coverage),
    similarity: pct(similarity),
    matched,
    missing,
    fallback,
    role,
    overlap: pct(overlap),
  };
}
