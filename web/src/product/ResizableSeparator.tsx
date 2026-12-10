import type { KeyboardEvent, PointerEvent } from "react";

interface Props {
  label: string;
  value: number;
  onChange: (value: number) => void;
  defaultValue?: number;
  minimum?: number;
  maximum?: number;
}

export default function ResizableSeparator({
  label,
  value,
  onChange,
  defaultValue = 50,
  minimum = 30,
  maximum = 70,
}: Props) {
  function resize(event: PointerEvent<HTMLButtonElement>) {
    const container = event.currentTarget.parentElement;
    if (!container) return;

    const bounds = container.getBoundingClientRect();
    const rtl = getComputedStyle(container).direction === "rtl";
    const distance = rtl ? bounds.right - event.clientX : event.clientX - bounds.left;
    const ratio = bounds.width > 0 ? (distance / bounds.width) * 100 : defaultValue;
    onChange(Math.round(Math.max(minimum, Math.min(maximum, ratio))));
  }

  function handleKeyDown(event: KeyboardEvent<HTMLButtonElement>) {
    if (!["ArrowLeft", "ArrowRight", "Home", "End", "Escape"].includes(event.key)) return;
    event.preventDefault();

    if (event.key === "Home") onChange(minimum);
    else if (event.key === "End") onChange(maximum);
    else if (event.key === "Escape") onChange(defaultValue);
    else {
      const rtl = document.documentElement.dir === "rtl";
      const increase = (event.key === "ArrowRight") !== rtl;
      onChange(Math.max(minimum, Math.min(maximum, value + (increase ? 3 : -3))));
    }
  }

  function releasePointer(event: PointerEvent<HTMLButtonElement>) {
    if (event.currentTarget.hasPointerCapture(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }
  }

  return (
    <button
      className="split-handle"
      type="button"
      role="separator"
      aria-label={label}
      aria-orientation="vertical"
      aria-valuemin={minimum}
      aria-valuemax={maximum}
      aria-valuenow={Math.round(value)}
      aria-valuetext={`${Math.round(value)}%`}
      aria-keyshortcuts="ArrowLeft ArrowRight Home End Escape"
      title={label}
      onPointerDown={(event) => {
        event.preventDefault();
        event.currentTarget.setPointerCapture(event.pointerId);
        resize(event);
      }}
      onPointerMove={(event) => {
        if (event.currentTarget.hasPointerCapture(event.pointerId)) resize(event);
      }}
      onPointerUp={releasePointer}
      onPointerCancel={releasePointer}
      onKeyDown={handleKeyDown}
      onDoubleClick={() => onChange(defaultValue)}
    />
  );
}
