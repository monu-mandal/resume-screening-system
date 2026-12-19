import { analyze } from "../src/engine.js";
import { resume, jobs } from "../src/examples.js";
const profiles = {
  "Data Analyst": resume,
  "Backend Engineer":
    "Platform developer. Shipped REST APIs in Python with FastAPI and PostgreSQL. Used Git, Docker and AWS for production releases.",
  "Registered Nurse":
    "Ward nurse providing patient care. Recorded vital signs, completed clinical documentation, and supervised medication administration. Certified in BLS.",
};
const rows = [];
for (const [profile, cv] of Object.entries(profiles)) {
  const scores = Object.entries(jobs).map(([role, job]) => [
    role,
    analyze(cv, job).score,
  ]);
  rows.push({ profile, ...Object.fromEntries(scores) });
  const relevant = scores.find(([role]) => role === profile)[1];
  if (scores.some(([role, score]) => role !== profile && score >= relevant))
    process.exitCode = 1;
}
console.table(rows);
