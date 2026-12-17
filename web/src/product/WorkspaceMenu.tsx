import { useEffect, useRef, type ReactNode } from "react";
import { ChevronDown } from "lucide-react";

/** Native disclosure semantics with a single transient menu, including keyboard dismissal. */
export default function WorkspaceMenu({ label, icon, className = "", children }: {
  label: string; icon?: ReactNode; className?: string; children: ReactNode;
}) {
  const ref = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const dismiss = (event: Event) => {
      if (element.open && !element.contains(event.target as Node)) element.open = false;
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key === "Escape" && element.open) {
        event.stopPropagation();
        element.open = false;
        element.querySelector("summary")?.focus();
      }
    };
    document.addEventListener("pointerdown", dismiss, true);
    document.addEventListener("focusin", dismiss);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", dismiss, true);
      document.removeEventListener("focusin", dismiss);
      document.removeEventListener("keydown", escape);
    };
  }, []);
  return <details className={"workspace-menu " + className} ref={ref}>
    <summary aria-label={label} title={label}>{icon ?? <>{label}<ChevronDown size={14} /></>}</summary>
    <div className="workspace-menu-items" onClick={(event) => {
      if ((event.target as Element).closest("button") && ref.current) ref.current.open = false;
    }}>{children}</div>
  </details>;
}
