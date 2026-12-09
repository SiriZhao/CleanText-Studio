import { Compartment, EditorState, Transaction } from "@codemirror/state";
import { defaultKeymap, history, historyKeymap } from "@codemirror/commands";
import { bracketMatching, defaultHighlightStyle, foldGutter, foldKeymap, indentOnInput, syntaxHighlighting } from "@codemirror/language";
import { markdown } from "@codemirror/lang-markdown";
import { searchKeymap } from "@codemirror/search";
import { EditorView, keymap, lineNumbers, highlightActiveLine, placeholder } from "@codemirror/view";
import { useEffect, useRef } from "react";

export function PromptEditor({ value, label, onChange }: { value: string; label: string; onChange: (value: string) => void }) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  const callback = useRef(onChange);
  const labelSlot = useRef(new Compartment());
  const initial = useRef(value);
  const initialLabel = useRef(label);
  callback.current = onChange;
  useEffect(() => {
    if (!host.current) return;
    view.current = new EditorView({
      parent: host.current,
      state: EditorState.create({ doc: initial.current, extensions: [
        history(), lineNumbers(), highlightActiveLine(), foldGutter(), bracketMatching(), indentOnInput(), markdown(),
        syntaxHighlighting(defaultHighlightStyle), EditorView.lineWrapping, placeholder(initialLabel.current),
        labelSlot.current.of(EditorView.contentAttributes.of({ "aria-label": initialLabel.current })),
        keymap.of([...searchKeymap, ...historyKeymap, ...foldKeymap, ...defaultKeymap]),
        EditorView.updateListener.of((change) => {
          if (change.docChanged && !change.transactions.some((tx) => tx.annotation(Transaction.addToHistory) === false)) {
            callback.current(change.state.doc.toString());
          }
        }),
      ] }),
    });
    return () => { view.current?.destroy(); view.current = null; };
  }, []);
  useEffect(() => {
    const editor = view.current;
    if (editor && editor.state.doc.toString() !== value) editor.dispatch({
      changes: { from: 0, to: editor.state.doc.length, insert: value },
      annotations: Transaction.addToHistory.of(false),
    });
  }, [value]);
  useEffect(() => view.current?.dispatch({ effects: labelSlot.current.reconfigure(EditorView.contentAttributes.of({ "aria-label": label })) }), [label]);
  return <div ref={host} className="prompt-code-editor" />;
}
