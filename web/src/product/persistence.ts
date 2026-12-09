import { useEffect, useRef, useState } from "react";

export function readProductData<T>(key: string, initial: T): T {
  try {
    const value: unknown = JSON.parse(localStorage.getItem(key) ?? "null");
    return value === null ? initial : value as T;
  } catch {
    return initial;
  }
}

export function usePersisted<T>(key: string, initial: T) {
  const [value, setValue] = useState(() => readProductData(key, initial));
  const [error, setError] = useState(false);
  const latest = useRef(value);
  latest.current = value;

  const persisted = useRef(value);
  const flush = useRef((): boolean => {
    if (Object.is(latest.current, persisted.current)) return true;
    try {
      localStorage.setItem(key, JSON.stringify(latest.current));
      persisted.current = latest.current;
      return true;
    } catch {
      return false;
    }
  });

  useEffect(() => {
    const timer = window.setTimeout(() => setError(!flush.current()), 220);
    return () => window.clearTimeout(timer);
  }, [value]);

  useEffect(() => {
    const save = () => { flush.current(); };
    window.addEventListener("pagehide", save);
    return () => {
      window.removeEventListener("pagehide", save);
      save();
    };
  }, []);

  return [value, setValue, error] as const;
}

export function downloadFile(name: string, content: BlobPart, type = "text/plain;charset=utf-8"): void {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export type Translate = (key: string, values?: Record<string, number | string>) => string;

export function sensitiveText(text: string): boolean {
  return /(?:sk-(?:proj-)?[A-Za-z0-9_-]{18,}|gh[pousr]_[a-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|(?:api[_-]?key|password|secret|access[_-]?token)\s*[:=]\s*["\x27]?[A-Za-z0-9_/-]{12,})/i.test(text);
}
