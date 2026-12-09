import { useCallback, useEffect, useRef, useState } from "react";
import { readProductData } from "./persistence";

const database = "cleantext-workspace";
const records = "documents";
export const workspaceKeys = ["cleantext-writing-v1", "cleantext-prompt-studio-v1", "cleantext-prompt-test-history-v1"] as const;
export type WorkspaceKey = (typeof workspaceKeys)[number];

function connect(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(database, 1);
    request.onupgradeneeded = () => request.result.createObjectStore(records);
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
    request.onblocked = () => reject(new Error("Workspace database is blocked"));
  });
}

async function transaction<T>(mode: IDBTransactionMode, operate: (store: IDBObjectStore) => () => T): Promise<T> {
  const db = await connect();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(records, mode);
      const value = operate(tx.objectStore(records));
      tx.oncomplete = () => resolve(value());
      tx.onabort = () => reject(tx.error);
    });
  } finally { db.close(); }
}

export async function readWorkspaceData(): Promise<Record<string, unknown>> {
  return transaction("readonly", (store) => {
    const entries = workspaceKeys.map((key) => [key, store.get(key)] as const);
    return () => Object.fromEntries(entries.flatMap(([key, request]) => {
      const value = request.result ?? readProductData<unknown>(key, undefined);
      return value === undefined ? [] : [[key, value]];
    }));
  });
}

export function writeWorkspaceData(data: Partial<Record<WorkspaceKey, unknown>>) {
  return transaction("readwrite", (store) => {
    for (const [key, value] of Object.entries(data)) {
      if (workspaceKeys.some((allowed) => allowed === key)) store.put(value, key);
    }
    return () => undefined;
  });
}

export function useWorkspaceData<T>(key: WorkspaceKey, initial: T, autosave = true) {
  const [record, setRecord] = useState<T>(() => readProductData(key, initial));
  const [ready, setReady] = useState(false);
  const [error, setError] = useState(false);
  const latest = useRef(record);
  const persisted = useRef<T | undefined>(undefined);
  const editing = useRef(false);
  latest.current = record;

  const update = useCallback((next: React.SetStateAction<T>) => {
    editing.current = true;
    setRecord(next);
  }, []);

  useEffect(() => {
    let active = true;
    const read = transaction("readonly", (store) => {
      const request = store.get(key);
      return () => (request.result ?? readProductData<T | undefined>(key, undefined)) as T | undefined;
    });
    void read.then((restored) => {
      if (!active) return;
      persisted.current = restored;
      if (!editing.current && restored !== undefined) setRecord(restored);
    }, () => { if (active) setError(true); }).finally(() => { if (active) setReady(true); });
    return () => { active = false; };
  }, [key]);

  useEffect(() => {
    if (!ready || !autosave) return;
    const timer = window.setTimeout(() => {
      const value = latest.current;
      if (Object.is(persisted.current, value)) return;
      void writeWorkspaceData({ [key]: value }).then(() => {
        persisted.current = value;
        setError(false);
      }, () => setError(true));
    }, 260);
    return () => window.clearTimeout(timer);
  }, [autosave, key, ready, record]);

  useEffect(() => {
    if (!autosave) return;
    const flush = () => {
      const value = latest.current;
      if ((ready || editing.current) && !Object.is(persisted.current, value)) {
        void writeWorkspaceData({ [key]: value }).catch(() => undefined);
      }
    };
    window.addEventListener("pagehide", flush);
    return () => { window.removeEventListener("pagehide", flush); flush(); };
  }, [autosave, key, ready]);

  const commit = useCallback(async (value: T) => {
    update(value);
    try {
      await writeWorkspaceData({ [key]: value });
      persisted.current = value;
      setError(false);
      return true;
    } catch {
      setError(true);
      return false;
    }
  }, [key, update]);
  return [record, update, error, ready, commit] as const;
}
