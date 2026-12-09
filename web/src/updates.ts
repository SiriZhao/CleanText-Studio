export type UpdateChannel = "stable" | "beta";
export type UpdateStatus =
  | "available"
  | "latest"
  | "skipped"
  | "snoozed"
  | "offline"
  | "rate-limited"
  | "failed"
  | "cancelled";

export interface ReleaseAsset {
  name: string;
  url: string;
}

export interface ReleaseInfo {
  version: string;
  publishedAt: string;
  notes: string;
  url: string;
  prerelease: boolean;
  assets: ReleaseAsset[];
}

export interface UpdateResult {
  status: UpdateStatus;
  currentVersion: string;
  release?: ReleaseInfo;
  recommendedAsset?: ReleaseAsset;
  checksumAsset?: ReleaseAsset;
}

export interface DesktopPackageTarget {
  os: string;
  arch: string;
  installKind: "installer" | "portable" | "unknown";
}

interface ParsedVersion {
  core: number[];
  revision: number;
  prerelease: string[];
}

interface CachedRelease {
  checkedAt: number;
  release: ReleaseInfo | null;
}

export const RELEASES_PAGE = "https://github.com/SiriZhao/CleanText-Studio/releases/latest";
const REPOSITORY = "SiriZhao/CleanText-Studio";
const RELEASE_API = "https://api.github.com/repos/" + REPOSITORY + "/releases";
const CACHE_TTL = 24 * 60 * 60 * 1000;
const REQUEST_TIMEOUT = 10_000;
const PRERELEASE_ORDER: Record<string, number> = { alpha: 0, a: 0, beta: 1, b: 1, rc: 2 };

function parseVersion(value: string): ParsedVersion {
  const match = /^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-r(0|[1-9]\d*)|-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$/i.exec(value.trim());
  const numbers = match?.slice(1, 5).map((part) => Number(part ?? 0));
  if (!match || !numbers?.every(Number.isSafeInteger)) throw new Error("Unsupported release version: " + value);
  return { core: numbers.slice(0, 3), revision: numbers[3], prerelease: match[5]?.toLowerCase().split(".") ?? [] };
}

function comparePrerelease(left: string[], right: string[]): number {
  if (left.length === 0 || right.length === 0) {
    if (left.length === right.length) return 0;
    return left.length === 0 ? 1 : -1;
  }
  for (let index = 0; index < Math.min(left.length, right.length); index += 1) {
    const a = left[index];
    const b = right[index];
    const aNumeric = /^\d+$/.test(a);
    const bNumeric = /^\d+$/.test(b);
    let order: number;
    if (aNumeric && bNumeric) {
      const first = BigInt(a);
      const second = BigInt(b);
      order = first === second ? 0 : first < second ? -1 : 1;
    } else if (aNumeric !== bNumeric) {
      order = aNumeric ? -1 : 1;
    } else {
      const aRank = PRERELEASE_ORDER[a] ?? 3;
      const bRank = PRERELEASE_ORDER[b] ?? 3;
      order = Math.sign(aRank - bRank);
      if (aRank === 3 && bRank === 3) order = a === b ? 0 : a < b ? -1 : 1;
    }
    if (order !== 0) return order;
  }
  return Math.sign(left.length - right.length);
}

export function compareVersions(left: string, right: string): number {
  const a = parseVersion(left);
  const b = parseVersion(right);
  for (let index = 0; index < a.core.length; index += 1) {
    const order = Math.sign(a.core[index] - b.core[index]);
    if (order !== 0) return order;
  }
  return comparePrerelease(a.prerelease, b.prerelease) || Math.sign(a.revision - b.revision);
}

function officialReleaseUrl(value: string, suffix: string[]): boolean {
  try {
    const url = new URL(value);
    const segments = url.pathname.slice(1).split("/").map(decodeURIComponent);
    const expected = [...REPOSITORY.split("/"), "releases", ...suffix];
    return url.origin === "https://github.com" && !url.username && !url.password && !url.search && !url.hash
      && segments.length === expected.length && expected.every((segment, index) => segment === segments[index]);
  } catch {
    return false;
  }
}

function parseRelease(value: unknown): ReleaseInfo {
  if (!value || typeof value !== "object") throw new Error("Invalid release response");
  const record = value as Record<string, unknown>;
  if (record.draft || typeof record.tag_name !== "string" || typeof record.prerelease !== "boolean") {
    throw new Error("Invalid published release");
  }
  const tag = record.tag_name;
  const parsed = parseVersion(tag);
  if (record.prerelease !== (parsed.prerelease.length > 0)) throw new Error("Inconsistent release channel");
  const url = typeof record.html_url === "string" ? record.html_url : "";
  if (!officialReleaseUrl(url, ["tag", tag])) throw new Error("Release page is outside the official repository");

  const assets = Array.isArray(record.assets)
    ? record.assets.flatMap((entry): ReleaseAsset[] => {
        if (!entry || typeof entry !== "object") return [];
        const asset = entry as Record<string, unknown>;
        const name = typeof asset.name === "string" ? asset.name : "";
        const assetUrl = typeof asset.browser_download_url === "string" ? asset.browser_download_url : "";
        return name && officialReleaseUrl(assetUrl, ["download", tag, name]) ? [{ name, url: assetUrl }] : [];
      })
    : [];
  return {
    version: tag.replace(/^v/i, ""),
    publishedAt: typeof record.published_at === "string" && Number.isFinite(Date.parse(record.published_at)) ? record.published_at : "",
    notes: typeof record.body === "string" ? record.body.slice(0, 65_536) : "",
    url,
    prerelease: record.prerelease,
    assets,
  };
}

function safeStorageGet(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function safeStorageSet(key: string, value: string | null): void {
  try {
    if (value === null) localStorage.removeItem(key);
    else localStorage.setItem(key, value);
  } catch {
    // Updates remain available when storage is disabled.
  }
}

function validateCachedRelease(release: ReleaseInfo): ReleaseInfo {
  if (!Array.isArray(release.assets)) throw new Error("Invalid cached release");
  const tag = new URL(release.url).pathname.split("/").at(-1);
  if (!tag || decodeURIComponent(tag).replace(/^v/i, "") !== release.version) throw new Error("Invalid cached tag");
  return parseRelease({
    tag_name: decodeURIComponent(tag),
    html_url: release.url,
    published_at: release.publishedAt,
    body: release.notes,
    prerelease: release.prerelease,
    assets: release.assets.map(({ name, url }) => ({ name, browser_download_url: url })),
  });
}

function getCache(channel: UpdateChannel): CachedRelease | undefined {
  try {
    const raw = safeStorageGet("cleantext-updates:" + channel);
    if (!raw) return undefined;
    const cache = JSON.parse(raw) as CachedRelease;
    if (!Number.isFinite(cache.checkedAt) || cache.checkedAt > Date.now()) return undefined;
    if (cache.release === null) return channel === "beta" ? cache : undefined;
    const release = validateCachedRelease(cache.release);
    return release.prerelease === (channel === "beta") ? { checkedAt: cache.checkedAt, release } : undefined;
  } catch {
    return undefined;
  }
}

function isFuture(key: string): boolean {
  const value = Number(safeStorageGet(key));
  return Number.isFinite(value) && value > Date.now();
}

export function selectReleaseAsset(assets: ReleaseAsset[], platform?: DesktopPackageTarget): ReleaseAsset | undefined {
  let pattern: RegExp | undefined;
  if (platform?.os === "windows" && platform.arch === "x86_64") {
    if (platform.installKind === "installer") pattern = /-windows-x64-(?:setup\.exe|installer\.(?:exe|msi))$/i;
    if (platform.installKind === "portable") pattern = /-windows-x64-portable\.zip$/i;
  } else if (platform?.os === "macos" && platform.arch === "aarch64") {
    pattern = /(?:-macos-arm64|_aarch64)\.(?:zip|dmg)$/i;
  } else if (platform?.os === "linux" && platform.arch === "x86_64") {
    pattern = /(?:-linux-x86_64|_(?:amd64|x86_64))\.(?:tar\.gz|appimage|deb|rpm)$/i;
  }
  const matched = pattern ? assets.filter(({ name }) => /^CleanText-Studio-/i.test(name) && pattern.test(name)) : [];
  return matched.length === 1 ? matched[0] : undefined;
}

function requestSignal(caller?: AbortSignal): AbortSignal {
  const timeout = AbortSignal.timeout(REQUEST_TIMEOUT);
  return caller ? AbortSignal.any([caller, timeout]) : timeout;
}

export async function checkForWebBuildUpdate(
  currentVersion: string,
  currentBuildId: string,
  signal?: AbortSignal,
): Promise<boolean> {
  try {
    const url = new URL(import.meta.env.BASE_URL + "version.json", window.location.origin);
    const response = await fetch(url, { cache: "no-store", signal: requestSignal(signal) });
    if (!response.ok) return false;
    const manifest = await response.json() as Record<string, unknown>;
    if (typeof manifest.version !== "string" || typeof manifest.buildId !== "string" || !manifest.buildId) return false;
    const order = compareVersions(manifest.version, currentVersion);
    return order > 0 || (order === 0 && manifest.buildId !== currentBuildId);
  } catch {
    return false;
  }
}

function releaseResult(currentVersion: string, release: ReleaseInfo | null, platform?: DesktopPackageTarget): UpdateResult {
  if (!release || compareVersions(release.version, currentVersion) <= 0) return { status: "latest", currentVersion };
  const skipped = safeStorageGet("cleantext-update-skipped");
  const snoozed = safeStorageGet("cleantext-update-snoozed");
  let status: UpdateStatus = "available";
  if (skipped === release.version) status = "skipped";
  else if (snoozed === release.version && isFuture("cleantext-update-snoozed-until")) status = "snoozed";
  const assets = compareVersions(release.version, "3.0.0-alpha.1") >= 0
    ? release.assets.filter(({ name }) => !/(?:portable|\.tar\.gz$|\.zip$)/i.test(name)) : release.assets;
  return {
    status,
    currentVersion,
    release,
    recommendedAsset: selectReleaseAsset(assets, platform),
    checksumAsset: release.assets.find(({ name }) => /^sha256sums(?:\.txt)?$/i.test(name)),
  };
}

function recordFailure(status: "failed" | "offline" | "rate-limited", response?: Response): void {
  const count = Math.min(6, Math.max(0, Number(safeStorageGet("cleantext-update-failures")) || 0) + 1);
  const retryAfter = response?.headers.get("retry-after") ?? "";
  const retryAt = /^\d+$/.test(retryAfter) ? Date.now() + Number(retryAfter) * 1000 : Date.parse(retryAfter);
  const reset = Number(response?.headers.get("x-ratelimit-reset")) * 1000;
  const backoff = Date.now() + 15 * 2 ** (count - 1) * 60 * 1000;
  safeStorageSet("cleantext-update-failures", String(count));
  safeStorageSet("cleantext-update-failure-status", status);
  safeStorageSet("cleantext-update-next-retry", String(Math.max(backoff, retryAt || 0, reset || 0)));
}

function newestPrerelease(payload: unknown): ReleaseInfo | null {
  if (!Array.isArray(payload)) throw new Error("Invalid GitHub release list");
  const previewReleases = payload.filter((item) => item && typeof item === "object" && item.prerelease === true && !item.draft);
  const releases = previewReleases.flatMap((item): ReleaseInfo[] => {
    try {
      return [parseRelease(item)];
    } catch {
      // An unsupported tag should not exclude the supported published releases.
      return [];
    }
  });
  if (previewReleases.length && !releases.length) throw new Error("No usable prerelease metadata");
  return releases.sort((left, right) => compareVersions(left.version, right.version)).at(-1) ?? null;
}

export async function checkForUpdates(
  currentVersion: string,
  channel: UpdateChannel,
  options: { force?: boolean; signal?: AbortSignal; platform?: DesktopPackageTarget } = {},
): Promise<UpdateResult> {
  if (options.signal?.aborted) return { status: "cancelled", currentVersion };
  const retryStatus = safeStorageGet("cleantext-update-failure-status");
  if (isFuture("cleantext-update-next-retry") && (retryStatus === "rate-limited" || !options.force)) {
    const status = retryStatus === "rate-limited" || retryStatus === "offline" ? retryStatus : "failed";
    return { status, currentVersion };
  }
  const cached = getCache(channel);
  if (!options.force && cached && Date.now() - cached.checkedAt < CACHE_TTL) {
    return releaseResult(currentVersion, cached.release, options.platform);
  }

  const headers = new Headers({ Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28" });
  const etag = cached ? safeStorageGet("cleantext-update-etag:" + channel) : null;
  if (etag) headers.set("If-None-Match", etag);
  const endpoint = RELEASE_API + (channel === "stable" ? "/latest" : "?per_page=50");

  try {
    const signal = requestSignal(options.signal);
    const response = await fetch(endpoint, { headers, signal, credentials: "omit", redirect: "error", cache: "no-store" });
    let release: ReleaseInfo | null;
    if (response.status === 304 && cached) {
      release = cached.release;
    } else if (response.status === 429 || (response.status === 403 &&
      (response.headers.get("x-ratelimit-remaining") === "0" || response.headers.has("retry-after")))) {
      recordFailure("rate-limited", response);
      return { status: "rate-limited", currentVersion };
    } else {
      if (!response.ok) throw new Error("GitHub returned " + response.status);
      const payload: unknown = await response.json();
      release = channel === "stable" ? parseRelease(payload) : newestPrerelease(payload);
      if (channel === "stable" && release?.prerelease) throw new Error("Stable channel returned a prerelease");
    }
    signal.throwIfAborted();
    safeStorageSet("cleantext-updates:" + channel, JSON.stringify({ checkedAt: Date.now(), release }));
    safeStorageSet("cleantext-update-etag:" + channel, response.headers.get("etag") ?? (response.status === 304 ? etag : null));
    safeStorageSet("cleantext-update-last-success", new Date().toISOString());
    safeStorageSet("cleantext-update-failures", null);
    safeStorageSet("cleantext-update-failure-status", null);
    safeStorageSet("cleantext-update-next-retry", null);
    return releaseResult(currentVersion, release, options.platform);
  } catch (error) {
    if (options.signal?.aborted) return { status: "cancelled", currentVersion };
    const status = error instanceof TypeError ? "offline" : "failed";
    recordFailure(status);
    return { status, currentVersion };
  }
}

export function skipRelease(version: string): void {
  safeStorageSet("cleantext-update-skipped", version);
}

export function remindAboutReleaseLater(version: string): void {
  safeStorageSet("cleantext-update-snoozed", version);
  safeStorageSet("cleantext-update-snoozed-until", String(Date.now() + CACHE_TTL));
}
