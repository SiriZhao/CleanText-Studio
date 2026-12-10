import { describe, expect, it } from "vitest";
import { errorKey } from "./native-intelligence";

describe("native intelligence errors", () => {
  it("shows the model-download error instead of the generic engine error", () => {
    expect(errorKey(new Error("download_failed: the model source could not be reached")))
      .toBe("product.error.download_failed");
  });

  it("keeps unknown engine failures on the safe generic message", () => {
    expect(errorKey(new Error("unexpected_backend_error")))
      .toBe("product.error.engine_failure");
  });
});
