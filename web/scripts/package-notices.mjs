import { copyFile, readFile, readdir, writeFile } from "node:fs/promises";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const output = join(root, "dist");
const lock = JSON.parse(await readFile(join(root, "package-lock.json"), "utf8"));
const iconLicense = await readFile(join(root, "..", "assets", "icons", "LUCIDE-LICENSE.txt"), "utf8");
const notices = ["## Lucide interface icons\n\n" + iconLicense.trimEnd()];
const inventory = [];

for (const [location, locked] of Object.entries(lock.packages)) {
  if (!location || locked.dev) continue;

  const directory = resolve(root, location);
  const metadata = JSON.parse(await readFile(join(directory, "package.json"), "utf8"));
  if (metadata.version !== locked.version || !metadata.license) {
    throw new Error("Missing or mismatched license metadata for " + location);
  }
  const files = await readdir(directory, { withFileTypes: true });
  const texts = files.filter((file) => file.isFile() && /^(?:licen[cs]e|copying|notice)(?:[._-]|$)/i.test(file.name));
  const component = metadata.name + "@" + metadata.version;
  const source = typeof metadata.repository === "string" ? metadata.repository : metadata.repository?.url;
  inventory.push("- " + component + " · " + metadata.license + (source ? " · " + source : ""));

  if (texts.length) {
    for (const file of texts.sort((a, b) => a.name.localeCompare(b.name))) {
      const contents = await readFile(join(directory, file.name), "utf8");
      notices.push("## " + component + " · " + file.name + "\n\n" + contents.trimEnd());
    }
  } else if (metadata.name === "isarray") {
    const readme = await readFile(join(directory, "README.md"), "utf8");
    const license = readme.match(/^## License\s*\n([\s\S]+)$/m);
    if (!license) throw new Error("Could not find the published isarray license");
    notices.push("## " + component + " · README.md\n\n" + license[1].trimEnd());
  } else {
    throw new Error("Missing published license text for " + component);
  }
}

await copyFile(join(root, "..", "LICENSE"), join(output, "LICENSE"));
await writeFile(join(output, "THIRD_PARTY_LICENSES.md"), [
  "# Browser runtime licenses",
  "The inventory covers the locked production dependency graph, including dependencies that the bundler can omit.",
  ...inventory,
  "See THIRD_PARTY_NOTICES.md for upstream license and notice texts.",
  "",
].join("\n"));
await writeFile(join(output, "THIRD_PARTY_NOTICES.md"), [
  "# Upstream license and notice texts",
  ...notices,
  "",
].join("\n\n"));
