import { defaultKeymap, history, historyKeymap } from "@codemirror/commands";
import { Annotation, Compartment, EditorState, Transaction } from "@codemirror/state";
import { searchKeymap } from "@codemirror/search";
import { EditorView, keymap, lineNumbers, placeholder } from "@codemirror/view";
import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";

const externalDocumentUpdate = Annotation.define<boolean>();

export interface SourceEditorHandle {
  focus: () => void;
  getSelectedText: () => string;
}

interface SourceEditorProps {
  value: string;
  label: string;
  placeholderText: string;
  wrap: boolean;
  showLineNumbers: boolean;
  readOnly: boolean;
  onChange: (value: string) => void;
}

const SourceEditor = forwardRef<SourceEditorHandle, SourceEditorProps>(function SourceEditor({
  value,
  label,
  placeholderText,
  wrap,
  showLineNumbers,
  readOnly,
  onChange,
}, forwardedRef) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  const callback = useRef(onChange);
  const lastLocalValue = useRef<string | undefined>(undefined);
  const initialValue = useRef(value);
  const lineNumbersSlot = useRef(new Compartment());
  const wrappingSlot = useRef(new Compartment());
  const editableSlot = useRef(new Compartment());
  const placeholderSlot = useRef(new Compartment());
  const attributesSlot = useRef(new Compartment());
  callback.current = onChange;

  useImperativeHandle(forwardedRef, () => ({
    focus: () => view.current?.focus(),
    getSelectedText: () => {
      const editor = view.current;
      if (!editor) return "";
      const selection = editor.state.selection.main;
      return selection.empty ? "" : editor.state.sliceDoc(selection.from, selection.to);
    },
  }), []);

  useEffect(() => {
    if (!host.current) return;
    const editor = new EditorView({
      parent: host.current,
      state: EditorState.create({
        doc: initialValue.current,
        extensions: [
          history(),
          keymap.of([...searchKeymap, ...historyKeymap, ...defaultKeymap]),
          lineNumbersSlot.current.of(showLineNumbers ? lineNumbers() : []),
          wrappingSlot.current.of(wrap ? EditorView.lineWrapping : []),
          editableSlot.current.of(EditorView.editable.of(!readOnly)),
          placeholderSlot.current.of(placeholder(placeholderText)),
          attributesSlot.current.of(EditorView.contentAttributes.of({
            id: "source-editor",
            "data-testid": "source-editor",
            "aria-label": label,
            "aria-describedby": "source-stats",
            "aria-multiline": "true",
            "aria-readonly": readOnly ? "true" : "false",
            role: "textbox",
            dir: "auto",
            spellcheck: "false",
          })),
          EditorView.updateListener.of((update) => {
            if (!update.docChanged || update.transactions.some((transaction) => transaction.annotation(externalDocumentUpdate))) return;
            const nextValue = update.state.doc.toString();
            lastLocalValue.current = nextValue;
            callback.current(nextValue);
          }),
        ],
      }),
    });
    view.current = editor;
    return () => {
      editor.destroy();
      view.current = null;
    };
  }, []);

  useEffect(() => {
    const editor = view.current;
    if (!editor) return;
    if (lastLocalValue.current === value) {
      lastLocalValue.current = undefined;
      return;
    }
    if (editor.state.doc.length === value.length && editor.state.doc.toString() === value) return;
    editor.dispatch({
      changes: { from: 0, to: editor.state.doc.length, insert: value },
      annotations: [externalDocumentUpdate.of(true), Transaction.addToHistory.of(false)],
    });
  }, [value]);

  useEffect(() => {
    const editor = view.current;
    if (!editor) return;
    editor.dispatch({ effects: [
      lineNumbersSlot.current.reconfigure(showLineNumbers ? lineNumbers() : []),
      wrappingSlot.current.reconfigure(wrap ? EditorView.lineWrapping : []),
      editableSlot.current.reconfigure(EditorView.editable.of(!readOnly)),
      placeholderSlot.current.reconfigure(placeholder(placeholderText)),
      attributesSlot.current.reconfigure(EditorView.contentAttributes.of({
        id: "source-editor",
        "data-testid": "source-editor",
        "aria-label": label,
        "aria-describedby": "source-stats",
        "aria-multiline": "true",
        "aria-readonly": readOnly ? "true" : "false",
        role: "textbox",
        dir: "auto",
        spellcheck: "false",
      })),
    ] });
  }, [label, placeholderText, readOnly, showLineNumbers, wrap]);

  return <div ref={host} className="source-editor-host" />;
});

export default SourceEditor;
