import { readFile, writeFile } from "node:fs/promises";

const [inputPath, lockPath = new URL("../package-lock.json", import.meta.url)] =
  process.argv.slice(2);
if (!inputPath) throw new Error("Pass the CycloneDX SBOM path.");

const bom = JSON.parse(await readFile(inputPath, "utf8"));
const lock = JSON.parse(await readFile(lockPath, "utf8"));
const packages = Object.entries(lock.packages)
  .filter(([location, entry]) => location && entry.version)
  .map(([location, entry]) => [
    entry.name ?? location.split("node_modules/").at(-1),
    entry.version,
    entry.license,
  ]);

for (const component of bom.components ?? []) {
  if (component.licenses?.length) continue;
  const match = packages.find(([name, version]) =>
    name === component.name && version === component.version,
  );
  const license = match?.[2];
  if (!license) {
    throw new Error(`No license metadata found for ${component.name}@${component.version}.`);
  }
  const name = typeof license === "string" ? license : license.type;
  if (!name) throw new Error(`Unsupported license metadata for ${component.name}.`);
  component.licenses = [{ license: { name } }];
  component.properties = [
    ...(component.properties ?? []),
    { name: "cleantext:license:source", value: "web/package-lock.json" },
  ];
}

const rootLicense = bom.metadata?.component?.licenses;
if (!rootLicense?.length) throw new Error("The Web SBOM root component has no license.");
const missing = (bom.components ?? []).filter((component) => !component.licenses?.length);
if (missing.length) {
  throw new Error("The SBOM still has unlicensed components: " + missing.map(({ name }) => name).join(", "));
}

await writeFile(inputPath, JSON.stringify(bom, null, 2) + "\n", "utf8");
console.log(`Recorded license metadata for ${bom.components.length} Web runtime components.`);
