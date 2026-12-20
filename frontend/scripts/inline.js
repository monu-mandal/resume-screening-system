import fs from "node:fs";
const read = (path) => fs.readFileSync(".demo/" + path, "utf8");
const html = read("index.html")
  .replace(
    /<script type="module" crossorigin src="([^"]+)"><\/script>/,
    (_, path) =>
      '<script type="module">' +
      read(path).replaceAll("</script", "<\\/script") +
      "</script>",
  )
  .replace(
    /<link rel="stylesheet" crossorigin href="([^"]+)">/,
    (_, path) => "<style>" + read(path) + "</style>",
  )
  .replaceAll(
    "./mark.svg",
    "data:image/svg+xml;base64," +
      fs.readFileSync("public/mark.svg").toString("base64"),
  );
if (html.includes("./assets/")) throw Error("Unresolved asset");
const notices = fs
  .readFileSync("public/NOTICES.txt", "utf8")
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;");
fs.writeFileSync(
  "../FolioMatch-Demo.html",
  html.replace("</body>", () => "<pre hidden>" + notices + "</pre></body>"),
);
