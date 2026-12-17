import binary from "./structure-binary";

export interface TableRegion {
  start: number;
  end: number;
  kind: "markdown" | "tsv" | "aligned";
  rows: string[][];
  recovered: boolean;
}

interface Structure {
  memory: WebAssembly.Memory;
  cts_abi(): number;
  cts_alloc(length: number): number;
  cts_free(ptr: number, total: number): void;
  cts_scan(ptr: number, length: number): number;
}

let instance: Structure | undefined;
function load(): Structure {
  if (!instance) {
    const data = atob(binary);
    const module = new WebAssembly.Module(Uint8Array.from(data, c => c.charCodeAt(0)));
    const api = new WebAssembly.Instance(module).exports as unknown as Structure;
    if (api.cts_abi() !== 1) throw new Error("structure_abi_mismatch");
    instance = api;
  }
  return instance;
}

// Memory can grow on either allocation. Never retain views across calls.
export function scanTables(text: string): TableRegion[] {
  const core = load();
  const bytes = new TextEncoder().encode(text);
  const input = core.cts_alloc(bytes.byteLength);
  if (!input) throw new RangeError("structure_input_limit");
  try {
    new Uint8Array(core.memory.buffer, input, bytes.length).set(bytes);
    const output = core.cts_scan(input, bytes.length);
    if (!output) throw new RangeError("structure_grid_limit");
    const size = new DataView(core.memory.buffer, output, 4).getUint32(0, true);
    try {
      const view = new Uint8Array(core.memory.buffer, output + 4, size);
      return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(view));
    } finally {
      core.cts_free(output, size + 4);
    }
  } finally {
    core.cts_free(input, bytes.length);
  }
}
