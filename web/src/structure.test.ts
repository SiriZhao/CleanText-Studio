import { describe, expect, it } from "vitest";
import examples from "../../evaluation/showcase/regions.json";
import { scanTables } from "./structure";

describe("CTS ABI 1 with the shared corpus", () => {
  for (const example of examples) {
    it(example.id, () => {
      const tables = scanTables(example.text);
      if (example.kind === null) {
        expect(tables).toEqual([]);
        return;
      }
      expect(tables).toHaveLength(1);
      expect(tables[0]).toMatchObject({
        start: 0, end: example.rows, kind: example.kind, recovered: example.recovered,
      });
      expect(tables[0].rows.map(row => row.length)).toEqual(Array(example.rows).fill(example.columns));
    });
  }
  it("recycles linear memory after growth and failed scans", () => {
    const source = "|x|y|\n|-|-|\n|🦀|$x_i$|\n\n";
    expect(scanTables(source.repeat(2000))).toHaveLength(2000);
    expect(() => scanTables("|a".repeat(1025))).toThrow(RangeError);
    expect(scanTables(source)[0].rows[2]).toEqual(["🦀", "$x_i$"]);
    expect(scanTables("")).toEqual([]);
  });
});
