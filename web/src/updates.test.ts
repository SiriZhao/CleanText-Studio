import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { checkForUpdates, checkForWebBuildUpdate, compareVersions, remindAboutReleaseLater, selectReleaseAsset, skipRelease } from "./updates";

function release(tag: string, prerelease = false): Record<string, unknown> {
  return {
    tag_name: tag,
    html_url: `https://github.com/SiriZhao/CleanText-Studio/releases/tag/${tag}`,
    published_at: "2026-12-02T00:00:00Z",
    body: "Release notes",
    prerelease,
    assets: [
      {
        name: "CleanText-Studio-v3.0.1-Windows-x64-Setup.exe",
        browser_download_url: "https://github.com/SiriZhao/CleanText-Studio/releases/download/" + tag + "/CleanText-Studio-v3.0.1-Windows-x64-Setup.exe",
      },
      {
        name: "SHA256SUMS.txt",
        browser_download_url: "https://github.com/SiriZhao/CleanText-Studio/releases/download/" + tag + "/SHA256SUMS.txt",
      },
    ],
  };
}

describe("release version ordering", () => {
  it("orders releases, rebuild revisions, and prerelease identifiers", () => {
    expect(compareVersions("v3.0.1", "v3.0.0")).toBeGreaterThan(0);
    expect(compareVersions("v3.1.0", "v3.0.1")).toBeGreaterThan(0);
    expect(compareVersions("v3.0.0-r2", "v3.0.0-r1")).toBeGreaterThan(0);
    expect(compareVersions("v3.0.0-r1", "v3.0.0")).toBeGreaterThan(0);
    expect(compareVersions("v3.1.0-alpha.1", "v3.1.0-beta.1")).toBeLessThan(0);
    expect(compareVersions("v3.1.0-beta.1", "v3.1.0-rc.1")).toBeLessThan(0);
    expect(compareVersions("v3.1.0-rc.1", "v3.1.0")).toBeLessThan(0);
    expect(compareVersions("v3.0.0-rc.1", "v3.0.0-rc.2")).toBeLessThan(0);
    expect(compareVersions("v3.0.0-rc.1", "v3.0.0")).toBeLessThan(0);
    expect(compareVersions("v2.5.5-r1", "v3.0.0-product-experience-preview.1")).toBeLessThan(0);
  });

  it("rejects malformed versions instead of comparing strings", () => {
    expect(() => compareVersions("v3.1", "v3.0.0")).toThrow("Unsupported release version");
  });
});

describe("release update checks", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("selects only the official stable release and saves its ETag", async () => {
    const fetchMock = vi.fn(async (_input: RequestInfo | URL, init?: RequestInit) => {
      expect(new Headers(init?.headers).get("If-None-Match")).toBeNull();
      return new Response(JSON.stringify(release("v3.0.1")), {
        status: 200,
        headers: { etag: '"release-1"', "content-type": "application/json" },
      });
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await checkForUpdates("v3.0.0", "stable", { force: true, platform: { os: "windows", arch: "x86_64", installKind: "installer" } });

    expect(result.status).toBe("available");
    expect(result.release?.version).toBe("3.0.1");
    expect(result.recommendedAsset?.name).toContain("Windows-x64-Setup");
    expect(result.checksumAsset?.name).toBe("SHA256SUMS.txt");
    expect(localStorage.getItem("cleantext-update-etag:stable")).toBe('"release-1"');
  });

  it("selects the newest prerelease on the beta channel", async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      expect(String(input)).toContain("/releases?per_page=50");
      return new Response(JSON.stringify([
        release("v3.1.0-alpha.1", true),
        release("v3.1.0-beta.1", true),
        release("v3.2.0", false),
      ]), { status: 200, headers: { "content-type": "application/json" } });
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await checkForUpdates("v3.0.1", "beta", { force: true });

    expect(result.status).toBe("available");
    expect(result.release?.version).toBe("3.1.0-beta.1");
    expect(result.release?.prerelease).toBe(true);
  });

  it("does not fall back to a stable release when the beta channel has no prereleases", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify([
      release("v3.2.0", false),
      release("v3.1.0", false),
    ]), { status: 200, headers: { "content-type": "application/json" } })));

    const result = await checkForUpdates("v3.0.1", "beta", { force: true });

    expect(result.status).toBe("latest");
    expect(result.release).toBeUndefined();
  });

  it("does not guess between Windows installer and portable packages", async () => {
    const payload = release("v3.0.1");
    (payload.assets as Array<Record<string, unknown>>).push({
      name: "CleanText-Studio-v3.0.1-Windows-x64-Portable.zip",
      browser_download_url: "https://github.com/SiriZhao/CleanText-Studio/releases/download/v3.0.1/CleanText-Studio-v3.0.1-Windows-x64-Portable.zip",
    });
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(payload), {
      status: 200,
      headers: { "content-type": "application/json" },
    })));

    const result = await checkForUpdates("v3.0.0", "stable", { force: true, platform: { os: "windows", arch: "x86_64", installKind: "unknown" } });

    expect(result.status).toBe("available");
    expect(result.recommendedAsset).toBeUndefined();
  });

  it("does not treat an older 2.x release as an update for a 3.x candidate", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(release("v2.5.5-r1")), {
      status: 200,
      headers: { "content-type": "application/json" },
    })));

    const result = await checkForUpdates("3.0.0-product-experience-preview.1", "stable", { force: true });

    expect(result.status).toBe("latest");
  });

  it("reports network failures as offline rather than latest", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => {
      throw new TypeError("Failed to fetch");
    }));

    const result = await checkForUpdates("3.0.0", "stable", { force: true });

    expect(result.status).toBe("offline");
    expect(result.status).not.toBe("latest");
  });

  it("uses the cached release on an ETag 304 response", async () => {
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(new Response(JSON.stringify(release("v3.0.1")), {
        status: 200,
        headers: { etag: '"release-1"', "content-type": "application/json" },
      }))
      .mockResolvedValueOnce(new Response(null, { status: 304 })));

    await checkForUpdates("3.0.0", "stable", { force: true });
    const result = await checkForUpdates("3.0.0", "stable", { force: true });

    expect(result.status).toBe("available");
    expect(result.release?.version).toBe("3.0.1");
  });

  it("keeps a specific skip and snooze across checks and announces newer releases", async () => {
    const network = vi.fn(async () => new Response(JSON.stringify(release("v3.0.1"))));
    vi.stubGlobal("fetch", network);
    await checkForUpdates("3.0.0", "stable");
    remindAboutReleaseLater("3.0.1");
    await expect(checkForUpdates("3.0.0", "stable")).resolves.toMatchObject({ status: "snoozed" });
    skipRelease("3.0.1");
    await expect(checkForUpdates("3.0.0", "stable")).resolves.toMatchObject({ status: "skipped" });
    expect(network).toHaveBeenCalledTimes(1);
    network.mockResolvedValueOnce(new Response(JSON.stringify(release("v3.0.2"))));
    await expect(checkForUpdates("3.0.0", "stable", { force: true })).resolves.toMatchObject({
      status: "available", release: { version: "3.0.2" },
    });
  });

  it("honors GitHub Retry-After even when a check is requested manually", async () => {
    const network = vi.fn(async () => new Response(null, { status: 429, headers: { "Retry-After": "3600" } }));
    vi.stubGlobal("fetch", network);
    await expect(checkForUpdates("3.0.0", "stable")).resolves.toMatchObject({ status: "rate-limited" });
    expect(Number(localStorage.getItem("cleantext-update-next-retry"))).toBeGreaterThan(Date.now() + 3500_000);
    await expect(checkForUpdates("3.0.0", "stable", { force: true })).resolves.toMatchObject({ status: "rate-limited" });
    expect(network).toHaveBeenCalledTimes(1);
  });

  it("discards package links belonging to another tag and rejects drafts", async () => {
    const data = release("v3.0.1");
    const malicious = { ...data, assets: [{ name: "SHA256SUMS.txt", browser_download_url: "https://github.com/SiriZhao/CleanText-Studio/releases/download/v2.5.5/SHA256SUMS.txt" }] };
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(new Response(JSON.stringify(malicious)))
      .mockResolvedValueOnce(new Response(JSON.stringify({ ...data, draft: true }))));
    await expect(checkForUpdates("3.0.0", "stable")).resolves.toMatchObject({ status: "available", release: { assets: [] } });
    await expect(checkForUpdates("3.0.0", "stable", { force: true })).resolves.toMatchObject({ status: "failed" });
  });

  it("cancels a pending check without recording a retry failure", async () => {
    vi.stubGlobal("fetch", vi.fn((_input: string, init: RequestInit) => new Promise<Response>((_resolve, reject) => {
      init.signal?.addEventListener("abort", () => reject(init.signal?.reason), { once: true });
    })));
    const controller = new AbortController();
    const pending = checkForUpdates("3.0.0", "stable", { signal: controller.signal });
    controller.abort();
    await expect(pending).resolves.toMatchObject({ status: "cancelled" });
    expect(localStorage.getItem("cleantext-update-next-retry")).toBeNull();
  });

  it("matches the official package names and excludes metadata files", () => {
    const assets = ["Windows-x64-Setup.exe", "Windows-x64-Portable.zip", "macOS-arm64.zip", "Linux-x86_64.tar.gz",
      "Linux-x86_64-SBOM.cdx.json", "Windows-x64-BUILD_MANIFEST.json"].map((suffix) => ({
      name: "CleanText-Studio-v3.0.1-" + suffix, url: "",
    }));
    expect(selectReleaseAsset(assets, { os: "windows", arch: "x86_64", installKind: "installer" })).toBe(assets[0]);
    expect(selectReleaseAsset(assets, { os: "windows", arch: "x86_64", installKind: "portable" })).toBe(assets[1]);
    expect(selectReleaseAsset(assets, { os: "macos", arch: "aarch64", installKind: "unknown" })).toBe(assets[2]);
    expect(selectReleaseAsset(assets, { os: "linux", arch: "x86_64", installKind: "unknown" })).toBe(assets[3]);
    expect(selectReleaseAsset(assets, { os: "linux", arch: "aarch64", installKind: "unknown" })).toBeUndefined();
  });
});

describe("Web build update checks", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("detects a newer Web release or build without refreshing the page", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      version: "3.0.1",
      buildId: "new-build",
    }), { status: 200, headers: { "content-type": "application/json" } })));

    await expect(checkForWebBuildUpdate("3.0.0", "old-build")).resolves.toBe(true);
  });

  it("ignores stale or unavailable manifests", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      version: "2.5.5-r1",
      buildId: "old-build",
    }), { status: 200, headers: { "content-type": "application/json" } })));
    await expect(checkForWebBuildUpdate("3.0.0", "new-build")).resolves.toBe(false);

    vi.stubGlobal("fetch", vi.fn(async () => new Response(null, { status: 503 })));
    await expect(checkForWebBuildUpdate("3.0.0", "new-build")).resolves.toBe(false);
  });
});
