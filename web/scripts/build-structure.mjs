import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const cwd = fileURLToPath(new URL("../../engine", import.meta.url));
const target = "wasm32-unknown-unknown";
execFileSync("cargo", ["build", "--locked", "--release", "--target", target, "--target-dir", "target"], {cwd, stdio: "inherit"});
const wasm = readFileSync(new URL("../../engine/target/wasm32-unknown-unknown/release/cts_structure.wasm", import.meta.url));
writeFileSync(new URL("../src/structure-binary.ts", import.meta.url), 'export default "' + wasm.toString("base64") + '";\n');
