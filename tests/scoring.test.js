import { test } from "node:test";
import assert from "node:assert/strict";
import { extract, analyze } from "../src/engine.js";
import { resume, jobs } from "../src/examples.js";
test("whole terms avoid misleading substring matches", () => {
  assert.deepEqual(extract("Copy JavaScript from GitHub"), [
    "GitHub",
    "JavaScript",
  ]);
  assert.deepEqual(extract("Python, Java. C++ C# SQL"), [
    "C#",
    "C++",
    "Java",
    "Python",
    "SQL",
  ]);
});
test("aliases count once and ignore case", () => {
  assert.deepEqual(
    extract("powerbi POWER BI microsoft power bi, js JavaScript"),
    ["JavaScript", "Power BI"],
  );
});
test("identical texts receive full credit", () => {
  assert.equal(analyze("Python, Java", "Python, Java").score, 100);
});
test("no minimum score", () =>
  assert.equal(analyze("Python SQL", "CPR Phlebotomy").score, 0));
test("unrecognized descriptions fall back to keyword counts", () => {
  const result = analyze("zebrafish", "zebrafish gecko");
  assert.equal(result.fallback, true);
  assert.equal(result.coverage, 50);
});
test("empty input has no artificial score", () =>
  assert.throws(() => analyze("", "the")));
test("sample roles produce explainable differences", () => {
  const [a, b, c] = Object.values(jobs).map((job) => analyze(resume, job));
  assert.deepEqual(a.missing, ["Power BI"]);
  assert.ok(a.score > b.score && b.score > c.score);
  assert.equal(c.score, 0);
  assert.equal(a.role, "");
  assert.equal(
    analyze(resume + " Power BI", jobs["Data Analyst"]).coverage,
    100,
  );
});
