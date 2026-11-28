import { defineConfig } from "vitest/config";

export default defineConfig({
  base: "/CleanText-Studio/",
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.ts"],
  },
});
