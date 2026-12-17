import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import packageInfo from "./package.json" with { type: "json" };
import { fileURLToPath } from "node:url";
import { randomUUID } from "node:crypto";

const releaseVersion = process.env.VITE_CLEANTEXT_VERSION ?? packageInfo.version;
if (!/^\d+\.\d+\.\d+(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$/.test(releaseVersion)) {
  throw new Error("Invalid CleanText release version");
}
const buildId = process.env.VITE_BUILD_ID ?? process.env.GITHUB_SHA ?? randomUUID();

export default defineConfig(({ mode }) => ({
  base: mode === "desktop" ? "./" : "/CleanText-Studio/",
  define: { __BUILD_ID__: JSON.stringify(buildId), __APP_VERSION__: JSON.stringify(releaseVersion) },
  plugins: [
    react(),
    tailwindcss(),
    {
      name: "cleantext-desktop-development-csp",
      transformIndexHtml: {
        order: "pre",
        handler(html, context) {
          if (!context.server) return html;
          return html.replace("script-src 'self' 'wasm-unsafe-eval';", "script-src 'self' 'wasm-unsafe-eval' 'unsafe-inline';").replace(
            "connect-src 'self' https://api.github.com ipc: http://ipc.localhost;",
            "connect-src 'self' http://127.0.0.1:1420 ws://127.0.0.1:1420 https://api.github.com ipc: http://ipc.localhost;",
          );
        },
      },
    },
    {
      name: "cleantext-web-build-manifest",
      generateBundle() {
        this.emitFile({
          type: "asset",
          fileName: "version.json",
          source: JSON.stringify({ version: releaseVersion, buildId }),
        });
      },
    },
  ],
  server: {
    host: "127.0.0.1",
    fs: { allow: [fileURLToPath(new URL("..", import.meta.url))] },
  },
  build: {
    outDir: mode === "desktop" ? "dist-desktop" : "dist",
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: "vendor-react", test: /node_modules\/(react|react-dom|scheduler)\// },
            { name: "vendor-ui", test: /node_modules\/(?:@radix-ui|lucide-react|motion)\// },
          ],
        },
      },
    },
  },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.ts", "src/**/*.test.tsx"],
  },
}));
