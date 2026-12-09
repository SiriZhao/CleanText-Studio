import { FileText, Plus, X } from "lucide-react";
import type { DocumentSelection } from "./platform";

export interface QueueEntry extends DocumentSelection {
  status: "queued" | "ready" | "converted" | "error";
  format?: string;
}

interface DocumentQueueProps {
  entries: QueueEntry[];
  activeId?: string;
  busy: boolean;
  open: () => void;
  select: (file: QueueEntry) => void;
  remove: (id: string) => void;
  t: (key: string, values?: Record<string, string | number>) => string;
}

export function DocumentQueue({ entries, activeId, busy, open, select, remove, t }: DocumentQueueProps) {
  const labels = {
    queued: "workspace.queue_pending",
    ready: "status.ready",
    converted: "conversion.converted",
    error: "workspace.convert_failed",
  };
  return (
    <section className="document-queue" aria-label={t("workspace.file_queue")}>
      <header className="queue-heading">
        <h2>{t("workspace.file_queue")}</h2>
        <button className="icon-button" type="button" onClick={open} disabled={busy}
          aria-label={t("workspace.add_files")} title={t("workspace.add_files")}>
          <Plus size={16} aria-hidden="true" />
        </button>
      </header>
      {entries.length ? (
        <ul className="queue-list">
          {entries.map((file) => (
            <li key={file.id} className="queue-entry" data-active={file.id === activeId}>
              <button type="button" className="queue-select" disabled={busy || file.id === activeId} onClick={() => select(file)}
                aria-current={file.id === activeId ? "true" : undefined} title={file.name}>
                <FileText size={15} aria-hidden="true" />
                <span><strong>{file.name}</strong><small>{file.format && file.format.toUpperCase() + " · "}{t(labels[file.status])}</small></span>
              </button>
              <button type="button" className="icon-button queue-remove" onClick={() => remove(file.id)} disabled={busy}
                aria-label={t("workspace.remove_file", { name: file.name })} title={t("workspace.remove_file", { name: file.name })}>
                <X size={15} aria-hidden="true" />
              </button>
            </li>
          ))}
        </ul>
      ) : <span className="queue-empty">{t("workspace.drop_files")}</span>}
    </section>
  );
}
