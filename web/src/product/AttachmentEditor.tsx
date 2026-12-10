import { useMemo, useRef, useState } from "react";
import type { Translate } from "./persistence";
import { attachmentSelection, attachmentText, matchingAttachmentSummary, normalizeAttachmentRanges,
  type Attachment, type AttachmentRange } from "./studio-domain";
import { writingDiff } from "./writing-tools";

export function AttachmentEditor({ item, count, budget, available, change, reload, remove, summarize, t }: {
  item: Attachment;
  count: (text: string) => number;
  budget: number;
  available: boolean;
  change: (value: Partial<Attachment>) => void;
  reload: () => void;
  remove: () => void;
  summarize: () => void;
  t: Translate;
}) {
  const sourceRef = useRef<HTMLTextAreaElement>(null);
  const [showChanges, setShowChanges] = useState(false);
  const changes = useMemo(() => showChanges && item.previous !== undefined
    ? writingDiff(item.previous, item.original, "lines") : [], [item.original, item.previous, showChanges]);
  const text = attachmentText(item);
  const included = item.include ? count([item.name, text].filter(Boolean).join("\n")) : 0;
  const stats = { characters: text.length, words: text.match(/\S+/gu)?.length ?? 0, tokens: count(text) };
  const label = (key: string) => t("product.prompt." + key);
  function selectedPassage(): AttachmentRange | undefined {
    const source = sourceRef.current;
    if (!source || source.selectionStart === source.selectionEnd) return;
    let { selectionStart: start, selectionEnd: end } = source;
    // Textareas normalize CRLF to LF. Persist offsets against the original file.
    for (const newline of item.original.matchAll(/\r\n/g)) {
      if (newline.index >= end) break;
      if (newline.index < start) start += 1;
      end += 1;
    }
    return { start, end };
  }
  function setRanges(ranges: AttachmentRange[] | undefined) {
    change({ ranges, start: 0, end: item.original.length, useSummary: false });
  }
  return <details>
    <summary>{item.name} · {stats.tokens} {t("product.ai.estimatedTokens")}</summary>
    <div className="product-fields">
      <label>{label("name")}<input value={item.name} onChange={(event) => change({ name: event.target.value })} /></label>
      <label>{label("tags")}<input value={item.tags ?? ""} onChange={(event) => change({ tags: event.target.value })} /></label>
      <label><input type="checkbox" checked={item.include} onChange={(event) => change({ include: event.target.checked })} />{label("include")}</label>
      <label>{label("source")}<textarea ref={sourceRef} rows={5} dir="auto" value={item.original}
        onChange={(event) => {
          const original = event.target.value;
          change({ original, start: 0, end: original.length, ranges: undefined, summary: undefined, useSummary: false });
        }} /></label>
      <div className="product-actions">
        <button type="button" disabled={!item.original || (item.ranges?.length ?? 0) >= 100} onClick={() => {
          const current = selectedPassage();
          if (current) setRanges(normalizeAttachmentRanges([...(item.ranges ?? []), current]));
        }}>{label("addPassage")}</button>
        <button type="button" onClick={() => setRanges(undefined)}>{t("product.context.full")}</button>
        <button type="button" onClick={reload}>{label("reloadAttachment")}</button>
      </div>
      {item.ranges?.map((range, index) => <details key={range.start + ":" + range.end}>
        <summary>{t("product.prompt.passage", { number: index + 1 })} · {count(item.original.slice(range.start, range.end))} {t("product.ai.estimatedTokens")}</summary>
        <pre className="product-preview">{item.original.slice(range.start, range.end)}</pre>
        <button type="button" onClick={() => setRanges(item.ranges?.filter((_, position) => index !== position))}>{label("remove")}</button>
      </details>)}
      <p>{t("product.prompt.attachmentStats", stats)}</p>
      {budget > 0 && item.include && <p>{t("product.prompt.attachmentShare", {
        tokens: included, budget, percent: Math.round(included / budget * 100),
      })}</p>}
      <label>{label("attachmentBudget")}<input type="number" min={0} step={1} value={item.budget ?? ""}
        onChange={(event) => change({ budget: Math.max(0, Math.trunc(event.target.valueAsNumber || 0)) || undefined })} /></label>
      {item.previous !== undefined && <details onToggle={(event) => setShowChanges(event.currentTarget.open)}>
        <summary>{t("product.editor.diff")}</summary>
        {showChanges && <div className="product-diff" dir="auto">{changes.map((change, index) => change.changed
          ? <div className="diff-change" key={index}><del>{change.original}</del><ins>{change.replacement}</ins></div>
          : <span key={index}>{change.original}</span>)}</div>}
      </details>}
      <button type="button" disabled={!available || !attachmentSelection(item).trim()} onClick={summarize}>{label("summarizeAttachment")}</button>
      {item.summary && <details><summary>{label("attachmentSummary")} · {item.summary.model}</summary>
        <pre className="product-preview">{item.summary.text}</pre>
        <label><input type="checkbox" checked={!!item.useSummary && matchingAttachmentSummary(item)}
          disabled={!matchingAttachmentSummary(item)}
          onChange={(event) => change({ useSummary: event.target.checked })} />{label("useAttachmentSummary")}</label>
      </details>}
      <button type="button" onClick={remove}>{label("remove")}</button>
    </div>
  </details>;
}
