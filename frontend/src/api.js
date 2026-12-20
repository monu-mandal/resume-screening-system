// Only send the two text fields. File bytes and filenames stay on the device.
export async function requestReport(resume, job, signal) {
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "omit",
    cache: "no-store",
    redirect: "error",
    body: JSON.stringify({ resume, job }),
    signal,
  });
  if (response.status === 422)
    throw Error("Check the length and content of both documents.");
  if (!response.ok)
    throw Error("Server analysis failed. Retry or choose On device.");
  const report = await response.json();
  if (
    !Number.isFinite(report.score) ||
    !Array.isArray(report.matched) ||
    !Array.isArray(report.missing)
  )
    throw Error("Unexpected report format. Choose On device to continue.");
  return report;
}
