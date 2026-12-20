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

import CFB from "cfb";
// Minimal Word 97 main story containing one uncompressed text piece.
function wordFixture(text) {
  const word = Buffer.alloc(512 + text.length * 2);
  word.writeUInt16LE(0xa5ec, 0);
  word.writeUInt16LE(0xc1, 2);
  word.writeUInt32LE(text.length, 76);
  word.writeUInt32LE(21, 422);
  word.write(text, 512, "utf16le");
  const table = Buffer.alloc(21);
  table[0] = 2;
  table.writeUInt32LE(16, 1);
  table.writeUInt32LE(text.length, 9);
  table.writeUInt32LE(512, 15);
  const file = CFB.utils.cfb_new();
  CFB.utils.cfb_add(file, "WordDocument", word);
  CFB.utils.cfb_add(file, "0Table", table);
  return CFB.write(file, { type: "buffer" });
}

for (const offline of [true, false]) {
  test(
    (offline ? "offline" : "hosted") +
      " document uploads keep the other input and refresh results",
    async ({ page, context }) => {
      await page.setContent("<p>Python Excel</p>");
      const pdf = await page.pdf();
      if (offline) await context.setOffline(true);
      await page.goto(
        offline ? pathToFileURL("../FolioMatch-Demo.html").href : "/#demo",
      );
      await expect(page.locator("#value")).toHaveText("66.3%");
      await expect(page.locator("#upload")).toBeVisible();
      const upload = (id, name, buffer) =>
        page.setInputFiles(id, {
          name,
          buffer,
          mimeType: "application/octet-stream",
        });
      const job = await page.inputValue("#job");
      await upload("#file", "resume.PDF", pdf);
      await expect(page.locator("#resume")).toHaveValue("Python Excel");
      await expect(page.locator("#job")).toHaveValue(job);
      await expect(page.locator("#results")).toBeHidden();
      await upload("#jobFile", "role.doc", wordFixture("SQL Python"));
      await expect(page.locator("#job")).toHaveValue("SQL Python");
      await upload(
        "#file",
        "resume.docx",
        Buffer.from(
          zipSync({
            "word/document.xml": strToU8(
              '<w:document xmlns:w="urn:word"><w:p><w:t>SQL Excel</w:t></w:p></w:document>',
            ),
          }),
        ),
      );
      await expect(page.locator("#resume")).toHaveValue("SQL Excel");
      await page.click("#run");
      await expect(page.locator("#hits")).toHaveText("SQL");
      await upload("#jobFile", "bad.doc", Buffer.from("wrong"));
      await expect(page.locator("#message")).toContainText("Cannot read");
      await expect(page.locator("#job")).toHaveValue("SQL Python");
      await upload("#jobFile", "long.txt", Buffer.alloc(20001, 65));
      await expect(page.locator("#message")).toContainText("20,000");
    },
  );
}
