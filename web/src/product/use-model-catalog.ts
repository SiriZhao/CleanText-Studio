import { useCallback, useEffect, useState } from "react";
import { nativeIntelligence, errorKey, type Catalog } from "./native-intelligence";
import { usePersisted } from "./persistence";

export function useModelCatalog(enabled: boolean) {
  const [catalog, setCatalog] = useState<Catalog>();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [selected, select] = usePersisted("cleantext-preferred-model", "");
  const refresh = useCallback(async (signal?: AbortSignal) => {
    if (!enabled) return;
    setLoading(true);
    try {
      const result = await nativeIntelligence<Catalog>("catalog", {}, signal);
      if (!signal?.aborted) { setCatalog(result); setError(""); }
    } catch (cause) {
      if (!signal?.aborted) setError(errorKey(cause));
    } finally { setLoading(false); }
  }, [enabled]);
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    void refresh(controller.signal);
    return () => controller.abort();
  }, [enabled, refresh]);
  const model = catalog?.models.some((entry) => entry.id === selected) ? selected
    : catalog?.models.find((entry) => entry.lifecycle === "ready")?.id ?? "";
  return { catalog, setCatalog, error, loading, model, select, refresh };
}
