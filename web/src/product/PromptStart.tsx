import { ArrowRight, BookOpen, Check, Code2, FilePlus2, FileText, History, PenLine, ScanSearch } from "lucide-react";
import type { Translate } from "./persistence";
import { officialTemplates, templateCategories, templateText } from "./prompt-templates";
import type { StudioAsset } from "./studio-domain";

const featured = [
  { id: "coding-feature", Icon: Code2 },
  { id: "assistant-creation", Icon: PenLine },
  { id: "research-fact-check", Icon: ScanSearch },
  { id: "academic-lit-review", Icon: BookOpen },
];
const aliases: Record<string, string> = { assistant: "general", tokens: "context", configuration: "skills" };

export default function PromptStart({ t, locale, template, select, brief, update, create, blank, recent, open }: {
  t: Translate; locale: string; template: typeof officialTemplates[number];
  select: (id: string) => void; brief: string; update: (value: string) => void;
  create: () => void; blank: () => void; recent: StudioAsset[]; open: (id: string) => void;
}) {
  const label = (key: string) => t("product.prompt." + key);
  const categoryName = (category: string) => t("product.template." + (aliases[category] ?? category));
  const current = templateText(template, locale);
  return <div className="prompt-quick-start">
    <h2><label htmlFor="prompt-brief">{label("objective")}</label></h2>
    <div className="prompt-composer">
      <textarea id="prompt-brief" rows={4} dir="auto" value={brief} placeholder={label("example")}
        onChange={(event) => update(event.target.value)} />
      <div className="prompt-start-actions">
        <select aria-label={label("templates")} title={label("moreTemplates")} value={template.id} onChange={(event) => select(event.target.value)}>
          {templateCategories.map((category) => <optgroup key={category} label={categoryName(category)}>
            {officialTemplates.filter((item) => item.category === category).map((item) =>
              <option value={item.id} key={item.id}>{templateText(item, locale).name}</option>)}
          </optgroup>)}
        </select>
        <button type="button" className="quiet-button" onClick={blank}><FilePlus2 size={16} />{label("blank")}</button>
        <button type="button" className="product-primary" onClick={create}>{label("create")}<ArrowRight size={16} /></button>
      </div>
    </div>
    <section className="prompt-choices">
      <h3>{label("templates")}</h3>
      <div className="prompt-featured">
        {featured.map(({ id, Icon }) => {
          const entry = officialTemplates.find((item) => item.id === id);
          if (!entry) return null;
          return <button type="button" key={id} aria-pressed={template.id === id} onClick={() => select(id)}>
            <Icon size={19} /><span>{templateText(entry, locale).name}</span>
            {template.id === id && <Check size={15} />}
          </button>;
        })}
      </div>
      <div className="prompt-template-preview" aria-live="polite">
        <strong>{current.name}</strong><span>{current.body}</span>
      </div>
    </section>
    {!!recent.length && <section className="prompt-recent">
      <h3><History size={15} />{label("recent")}</h3>
      {recent.map((entry) => <button type="button" className="quiet-button" key={entry.id} onClick={() => open(entry.id)}>
        <FileText size={15} /><span>{entry.title || label("untitled")}</span><small>{t("product.kind." + entry.kind)}</small>
      </button>)}
    </section>}
  </div>;
}
