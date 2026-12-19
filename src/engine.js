import roles from "../data/skills_brain.json" with { type: "json" };

const families = {
  SQL: [
    "structured query language",
    "structure query language sql",
    "structured query language sql",
  ],
  Java: ["oracle java", "sun microsystems java"],
  JavaScript: ["js"],
  TypeScript: ["ts"],
  Python: ["py"],
  React: ["react.js", "reactjs"],
  "Node.js": ["nodejs", "node js"],
  Excel: ["microsoft excel", "ms excel"],
  "Power BI": ["powerbi", "microsoft power bi"],
  AWS: ["amazon web services", "amazon web services aws software"],
  Azure: ["microsoft azure"],
  GitHub: ["git hub"],
  Git: [],
  "C++": [],
  "C#": [],
  PostgreSQL: ["postgres"],
  Tableau: [],
  NumPy: ["num py"],
  pandas: [],
  "scikit-learn": ["sklearn", "scikit learn"],
  "Machine learning": [],
  "Data analysis": [],
  "Data visualization": ["data visualisation"],
  "A/B testing": [],
  Statistics: [],
  ETL: [],
  Docker: [],
  Kubernetes: ["k8s"],
  HTML: ["html5"],
  CSS: ["css3"],
  "Next.js": ["nextjs"],
  "REST API": ["rest apis", "restful apis", "restful api"],
  "CI/CD": [],
  Django: [],
  Flask: [],
  FastAPI: [],
  MySQL: [],
  MongoDB: [],
  Redis: [],
  Linux: [],
  Figma: [],
  Spark: ["apache spark"],
  "Patient care": [],
  CPR: [],
  "Clinical documentation": [],
  "Medication administration": [],
  "Vital signs": [],
  Phlebotomy: [],
  BLS: ["basic life support"],
  "Infection control": [],
};
const stop = new Set(
  "a an the at on in to from by into and for or of with is as this that are it be using use our their your you we will has have can experience skills work working team required seeking strong must role job years ability knowledge looking including".split(
    " ",
  ),
);
// Preserve punctuation inside technical terms without matching substrings.
const tokenize = (text) =>
  text.normalize("NFKC").match(/\.?[\p{L}\d]+(?:\.[\p{L}\d]+)*(?:\+\+|#)?/gu) ||
  [];
const key = (s) => tokenize(s).join(" ").toLowerCase();
const labels = new Map();
for (const [label, aliases] of Object.entries(families))
  for (const s of [label, ...aliases]) labels.set(key(s), label);
const ignored = new Set(
  "j xv analyze design dig jet go access word outlook teams project slack excel windows office zoom rust spark swift notion unity".split(
    " ",
  ),
);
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
