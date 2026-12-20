import { test, expect } from "@playwright/test";
import { pathToFileURL } from "node:url";
import { zipSync, strToU8 } from "fflate";
test("demo explains matches and restores the original text", async ({
  page,
}) => {
  await page.goto("/");
  await page.fill("#job", "My job");
  await page.click("#demo");
  await expect(page.locator("#value")).toHaveText("66.3%");
  await page.locator("#hits button", { hasText: "Python" }).click();
  await expect(page.locator("#records")).toContainText("transaction data");
  await page.click("#close");
  await page.getByRole("button", { name: "Registered Nurse" }).click();
  await expect(page.locator("#value")).toHaveText("0%");
  await page.click("#exit");
  await expect(page.locator("#job")).toHaveValue("My job");
});
test("offline mobile demo and edited report", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto(pathToFileURL("../FolioMatch-Demo.html").href);
  await expect(page.locator("#value")).toHaveText("66.3%");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    360,
  );
  await page.fill("#resume", "SQL");
  await expect(page.locator("#results")).toBeHidden();
  await page.click("#run");
  await expect(page.locator("#hits")).toHaveText("SQL");
  await page.click("#history");
  await expect(page.locator("details")).toHaveCount(2);
});
test("DOCX table, malformed PDF and TXT", async ({ page }) => {
  await page.goto("/");
  const upload = (name, buffer) =>
    page.setInputFiles("#file", {
      name,
      mimeType: "application/octet-stream",
      buffer,
    });
  await upload("bad.pdf", Buffer.from("no"));
  await expect(page.locator("#message")).toContainText("Cannot read");
  await upload(
    "test.docx",
    Buffer.from(
      zipSync({
        "word/document.xml": strToU8(
          '<w:document xmlns:w="urn:word"><w:tbl><w:tr><w:tc><w:p><w:r><w:t>SQL</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:document>',
        ),
      }),
    ),
  );
  await expect(page.locator("#resume")).toHaveValue("SQL");
  await upload("test.txt", Buffer.from("GitHub"));
  await expect(page.locator("#resume")).toHaveValue("GitHub");
});
test("opt-in API receives only the texts and matches local scoring", async ({
  page,
}) => {
  const requests = [];
  page.on("request", (r) => {
    if (r.url().endsWith("/api/analyze")) requests.push(r.postDataJSON());
  });
  await page.goto("/#demo");
  await expect(page.locator("#value")).toHaveText("66.3%");
  expect(requests).toHaveLength(0);
  await page.selectOption("#processor", "api");
  await page.click("#run");
  await expect(page.locator("#processed")).toHaveText("Scored by Python API");
  await expect(page.locator("#value")).toHaveText("66.3%");
  expect(Object.keys(requests[0]).sort()).toEqual(["job", "resume"]);
  await page.route("**/api/analyze", (route) => route.abort());
  await page.click("#run");
  await expect(page.locator("#message")).toContainText("Cannot reach");
  await page.selectOption("#processor", "local");
  await page.click("#run");
  await expect(page.locator("#processed")).toHaveText("Scored on device");
});
