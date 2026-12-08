// 用 node-unrar-js 解 RAR5：node extract.js <rar> <outdir>
const fs = require("fs");
const path = require("path");
const { createExtractorFromFile } = require("node-unrar-js");

(async () => {
  const [rar, out] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const extractor = await createExtractorFromFile({
    filepath: rar,
    targetPath: out,
  });
  const list = extractor.extract();
  let n = 0;
  for (const f of list.files) {
    if (!f.fileHeader.flags.directory) n++;
    console.log((f.fileHeader.flags.directory ? "D " : "F ") + f.fileHeader.name);
  }
  console.log("files: " + n + " -> " + path.resolve(out));
})();
