import { requestReport } from "./api.js";
import "./style.css";
import {
  createIcons,
  ScanLine,
  History,
  CircleHelp,
  Moon,
  Sun,
  Play,
  X,
  Download,
  FileUser,
  BriefcaseBusiness,
  WandSparkles,
  SlidersHorizontal,
  RotateCcw,
  ArrowRight,
  ShieldCheck,
} from "lucide";
import { resume as sample, jobs } from "./examples.js";
import { analyze, extract } from "./engine.js";
const offline = import.meta.env.MODE === "standalone";
const $ = (id) => document.getElementById(id);
const icons = {
  ScanLine,
  History,
  CircleHelp,
  Moon,
  Sun,
  Play,
  X,
  Download,
  FileUser,
  BriefcaseBusiness,
  WandSparkles,
  SlidersHorizontal,
  RotateCcw,
  ArrowRight,
  ShieldCheck,
};
createIcons({ icons });
const dialog = document.querySelector("dialog");
const reports = [];
let current = null,
  backup = null,
  selected = "",
  filename = "",
  loading = false;
function message(text) {
  $("message").textContent = text;
}
let pending = null;
function invalidate() {
  pending?.abort();
  pending = null;
  $("run").disabled = false;
  current = null;
  $("results").hidden = true;
  message("");
}
function words(text) {
  const n = text.match(/\S+/g)?.length || 0;
  return n + " word" + (n === 1 ? "" : "s");
}
function update() {
  invalidate();
  $("source").textContent =
    (filename ? filename + " · " : "") + words($("resume").value);
  $("count").textContent = words($("job").value);
}
function mode(paste) {
  $("drop").hidden = paste;
  $("resumeBox").hidden = !paste;
  for (const id of ["paste", "upload"]) {
    const active = (id === "paste") === paste;
    $(id).classList.toggle("active", active);
    $(id).setAttribute("aria-pressed", active);
  }
}
function fill(resume, job, file = "", paste = !!resume) {
  filename = file;
  $("resume").value = resume;
  $("job").value = job;
  mode(paste);
  update();
}
function target() {
  const n = $("threshold").value;
  $("target").textContent = n + "%";
  if (current)
    $("status").textContent =
      (current.score >= n ? "Meets " : "Below ") + n + "% target";
}
function evidence(item, matched) {
  $("title").textContent = item;
  $("info").hidden = true;
  const list = $("records");
  list.hidden = false;
  list.replaceChildren();
  for (const [id, title] of [
    ["job", "Job description"],
    ["resume", "Resume"],
  ]) {
    const heading = document.createElement("h3");
    heading.textContent = title;
    list.append(heading);
    const text = $(id).value;
    const matches = text.split(/\n+|(?<=[.!?])\s+/).filter((line) =>
      current.fallback
        ? line
            .toLowerCase()
            .split(/[^\p{L}\d+#.]+/u)
            .some((w) => w.replace(/\.$/, "") === item)
        : extract(line).includes(item),
    );
    const body = document.createElement("p");
    body.textContent =
      id === "resume" && !matched
        ? "No matching term detected."
        : matches.slice(0, 3).join(" ") ||
          "This phrase spans multiple lines. Check the full text below the report.";
    list.append(body);
  }
  dialog.showModal();
}
function tags(id, items) {
  $(id).replaceChildren(
    ...items.map((item) => {
      const tag = document.createElement("button");
      tag.textContent = item;
      tag.title = "View supporting text";
      tag.onclick = () => evidence(item, id === "hits");
      return tag;
    }),
  );
  if (!items.length) $(id).textContent = "None";
}
function show(report) {
  current = report;
  $("reportTitle").textContent = selected
    ? "Match report · " + selected
    : "Match report";
  const {
    score,
    coverage,
    similarity,
    matched,
    missing,
    fallback,
    role,
    overlap,
  } = report;
  $("results").hidden = false;
  document.querySelector(".ring").style.setProperty("--score", score + "%");
  $("value").textContent = score + "%";
  $("coverage").textContent = coverage + "%";
  $("cov").value = coverage;
  $("similarity").textContent = similarity + "%";
  $("sim").value = similarity;
  $("metric").textContent = fallback ? "Keyword coverage" : "Skill coverage";
  $("yes").textContent =
    (fallback ? "Matched keywords" : "Matched skills") + " · " + matched.length;
  $("no").textContent = "Not found in resume · " + missing.length;
  tags("hits", matched);
  tags("gaps", missing);
  $("tip").textContent = missing.length
    ? "If you have experience with " +
      missing.slice(0, 2).join(" or ") +
      ", describe a specific project or outcome."
    : "All detected terms appear in your resume. Check that your examples demonstrate them.";
  $("role").textContent = role
    ? "Related occupation: " + role + " (" + overlap + "% skill similarity)."
    : "";
  target();
}
async function run() {
  const text = $("resume").value.trim(),
    job = $("job").value.trim();
  invalidate();
  if (!text || !job) {
    message(
      !text
        ? "Add a resume or try the live demo."
        : "Add a job description or use the sample.",
    );
    $(!text ? ($("drop").hidden ? "resume" : "drop") : "job").focus();
    return;
  }
  const remote = $("processor").value === "api";
  const controller = new AbortController();
  pending = controller;
  const timeout = setTimeout(() => controller.abort(), 30000);
  try {
    if (remote) {
      message("Analyzing text with the Python API…");
      $("run").disabled = true;
    }
    const result = remote
      ? await requestReport(text, job, controller.signal)
      : analyze(text, job);
    if (pending !== controller) return;
    message("");
    $("processed").textContent = remote
      ? "Scored by Python API"
      : "Scored on device";

    const label = selected || filename || "Pasted resume";
    reports.unshift({
      result,
      label,
      time: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      }),
    });
    reports.length = Math.min(10, reports.length);
    show(result);
    $("results").focus({ preventScroll: true });
    if (!backup || $("samples").getBoundingClientRect().top < 0)
      $(backup ? "samples" : "results").scrollIntoView({ block: "start" });
  } catch (err) {
    if (pending === controller)
      message(
        controller.signal.aborted || err instanceof TypeError
          ? "Cannot reach the Python API. Retry or choose On device."
          : err.message,
      );
  } finally {
    clearTimeout(timeout);
    if (pending === controller) {
      pending = null;
      $("run").disabled = false;
    }
  }
}
function choose(title) {
  const demoResume = backup ? $("resume").value || sample : sample;
  if (!backup)
    backup = [$("resume").value, $("job").value, filename, $("drop").hidden];
  selected = title;
  $("samples").hidden = false;
  $("demo").hidden = true;

  for (const btn of $("roles").children) {
    btn.classList.toggle("active", btn.textContent === title);
    btn.setAttribute("aria-pressed", btn.textContent === title);
  }
  fill(demoResume, jobs[title]);
  run();
}
for (const title of Object.keys(jobs)) {
  const btn = document.createElement("button");
  btn.textContent = title;
  btn.onclick = () => choose(title);
  $("roles").append(btn);
}
function exit() {
  if (!backup) return;

  fill(...backup);
  backup = null;
  selected = "";
  $("samples").hidden = true;
  $("demo").hidden = false;
}
$("exit").onclick = exit;
$("demo").onclick = () => choose("Data Analyst");
$("home").onclick = () => {
  exit();
  window.scrollTo(0, 0);
};
$("resume").oninput = () => {
  filename = "";
  update();
};
$("job").oninput = () => {
  update();
  if (backup) {
    selected = "Edited demo";
    for (const b of $("roles").children) {
      b.classList.remove("active");
      b.setAttribute("aria-pressed", "false");
    }
  }
};
$("clearResume").onclick = () => {
  filename = "";
  $("resume").value = "";
  update();
  $("resume").focus();
};
$("clearJob").onclick = () => {
  $("job").value = "";
  $("job").oninput();
  $("job").focus();
};
$("example").onclick = () => {
  if (
    !$("job").value ||
    confirm("Replace the job description with the data analyst sample?")
  ) {
    $("job").value = jobs["Data Analyst"];
    $("job").oninput();
  }
};
$("threshold").oninput = target;
$("run").onclick = run;
$("reset").onclick = () => {
  if (backup) {
    exit();
    return;
  }
  fill("", "");
  $("threshold").value = 60;
  target();
};
$("print").onclick = () => window.print();
$("theme").onclick = () => {
  const dark = document.body.classList.toggle("dark");
  $("theme").innerHTML = dark
    ? '<i data-lucide="sun"></i>'
    : '<i data-lucide="moon"></i>';
  createIcons({ icons });
};
$("help").setAttribute("aria-label", "How it works");
$("close").onclick = () => dialog.close();
$("help").onclick = () => {
  $("title").textContent = "How it works";
  $("info").hidden = false;
  $("records").hidden = true;
  dialog.showModal();
};
$("history").onclick = () => {
  $("title").textContent = "Session history";
  $("info").hidden = true;
  const list = $("records");
  list.hidden = false;
  list.replaceChildren();
  const note = document.createElement("p");
  note.textContent = reports.length
    ? "Report snapshots only. Reloading this page clears your history."
    : "Run an analysis to see your reports here.";
  list.append(note);
  for (const { label, result, time } of reports) {
    const row = document.createElement("details"),
      summary = document.createElement("summary");
    summary.textContent = time + " · " + label + " · " + result.score + "%";
    row.append(summary);
    for (const line of [
      "Coverage " +
        result.coverage +
        "% · Similarity " +
        result.similarity +
        "%",
      "Matched: " + (result.matched.join(", ") || "None"),
      "Not found: " + (result.missing.join(", ") || "None"),
    ]) {
      const p = document.createElement("p");
      p.textContent = line;
      row.append(p);
    }
    list.append(row);
  }
  if (reports.length) {
    const clear = document.createElement("button");
    clear.textContent = "Clear history";
    clear.onclick = () => {
      reports.length = 0;
      dialog.close();
    };
    list.append(clear);
  }
  dialog.showModal();
};
if (!offline && import.meta.env.MODE !== "static") {
  $("processing").hidden = false;
  $("processor").onchange = () => {
    invalidate();
    const remote = $("processor").value === "api";
    $("privacy").textContent = remote
      ? "Analysis sends both texts to this server. Files stay on your device."
      : "Your text stays in this browser.";
    $("notice").textContent = remote
      ? "The API processes text without saving it."
      : "Your documents stay in this browser. Nothing is uploaded.";
  };
}
mode(false);
$("jobUpload").onclick = () => $("jobFile").click();
$("jobFile").onchange = () => {
  read($("jobFile").files[0], true);
  $("jobFile").value = "";
};
$("upload").onclick = () => {
  if ($("resume").value) $("file").click();
  else mode(false);
};
$("paste").onclick = () => {
  mode(true);
  $("resume").focus();
};
$("drop").onclick = () => $("file").click();
$("file").onchange = () => {
  read($("file").files[0]);
  $("file").value = "";
};
$("drop").ondragover = (e) => {
  e.preventDefault();
  $("drop").classList.add("over");
};
$("drop").ondragleave = () => $("drop").classList.remove("over");
$("drop").ondrop = (e) => {
  e.preventDefault();
  $("drop").classList.remove("over");
  read(e.dataTransfer.files[0]);
};
if (offline || location.hash === "#demo") choose("Data Analyst");
async function read(file, isJob = false) {
  if (!file || loading) return;
  loading = true;
  invalidate();
  const controls = [
    ...document.querySelectorAll("main button,textarea,select"),
  ];
  controls.forEach((el) => (el.disabled = true));
  message("Reading document on this device…");
  try {
    const { parse } = await import("./parse.js");
    const text = await parse(file, message);
    if (isJob && text.length > 20000)
      throw Error("Please shorten the job description to 20,000 characters.");
    const resume = isJob ? $("resume").value : text;
    const job = isJob ? text : $("job").value;
    const name = isJob ? filename : file.name;
    if (backup) exit();
    fill(resume, job, name);
    message("Review the extracted text before analyzing.");
  } catch (e) {
    message(e.message || "Cannot read document. Paste the text instead.");
  } finally {
    loading = false;
    controls.forEach((el) => (el.disabled = false));
  }
}
