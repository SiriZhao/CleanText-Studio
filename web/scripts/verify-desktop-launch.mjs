import { createHash } from "node:crypto";
import { spawn } from "node:child_process";
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { setTimeout as delay } from "node:timers/promises";

const [executableArgument, profileArgument, evidenceArgument, versionArgument] = process.argv.slice(2);
if (!executableArgument || !profileArgument || !evidenceArgument || !versionArgument) {
  throw new Error("Expected an installed executable, isolated profile directory, evidence path, and release version.");
}

const executable = path.resolve(executableArgument);
const profile = path.resolve(profileArgument);
const evidencePath = path.resolve(evidenceArgument);
const dataHome = path.join(profile, "data");
const configHome = path.join(profile, "config");
const userData = path.join(profile, "user-data");
const evidence = {
  status: "NOT_RUN",
  version: versionArgument,
  platform: process.platform,
  architecture: process.arch,
  executable,
  executableSha256: createHash("sha256").update(await readFile(executable)).digest("hex"),
  userDataDirectoryWrite: "NOT_RUN",
  launchAttempts: [],
  uiAutomation: "NOT_RUN",
};

await Promise.all([
  mkdir(dataHome, { recursive: true }),
  mkdir(configHome, { recursive: true }),
  mkdir(userData, { recursive: true }),
]);

const writeProbe = path.join(dataHome, "install-launch-probe.txt");
await writeFile(writeProbe, versionArgument, "utf8");
if ((await readFile(writeProbe, "utf8")) !== versionArgument) {
  throw new Error("The installed application user-data location failed its write/read check.");
}
await rm(writeProbe);
evidence.userDataDirectoryWrite = "PASS";

async function launchAndCheck(attempt) {
  const stdout = [];
  const stderr = [];
  const application = spawn(executable, [], {
    cwd: path.dirname(executable),
    env: {
      ...process.env,
      CLEANTEXT_DATA_HOME: dataHome,
      CLEANTEXT_CONFIG_HOME: configHome,
      WEBVIEW2_USER_DATA_FOLDER: userData,
      XDG_DATA_HOME: dataHome,
      XDG_CONFIG_HOME: configHome,
    },
    stdio: ["ignore", "pipe", "pipe"],
  });
  application.stdout.on("data", (chunk) => stdout.push(String(chunk)));
  application.stderr.on("data", (chunk) => stderr.push(String(chunk)));

  const earlyExit = new Promise((resolve) => {
    application.once("error", (error) => resolve({ error: error.message }));
    application.once("exit", (code, signal) => resolve({ code, signal }));
  });
  const outcome = await Promise.race([
    delay(attempt === 1 ? 8_000 : 4_000).then(() => null),
    earlyExit,
  ]);
  if (outcome) {
    throw new Error(`Installed application launch ${attempt} ended before its smoke window: ${JSON.stringify({ outcome, stdout, stderr })}`);
  }

  application.kill("SIGTERM");
  const stopped = await Promise.race([
    new Promise((resolve) => application.once("exit", () => resolve(true))),
    delay(5_000).then(() => false),
  ]);
  if (!stopped) {
    application.kill("SIGKILL");
    throw new Error(`Installed application launch ${attempt} did not stop after SIGTERM.`);
  }

  return { attempt, remainedRunning: true, closed: true };
}

try {
  evidence.launchAttempts.push(await launchAndCheck(1));
  evidence.launchAttempts.push(await launchAndCheck(2));
  evidence.status = "PASS";
} catch (error) {
  evidence.status = "FAIL";
  evidence.failure = error instanceof Error ? error.message : String(error);
} finally {
  await mkdir(path.dirname(evidencePath), { recursive: true });
  await writeFile(evidencePath, JSON.stringify(evidence, null, 2) + "\n", "utf8");
}

console.log(JSON.stringify(evidence));
if (evidence.status !== "PASS") process.exitCode = 1;
