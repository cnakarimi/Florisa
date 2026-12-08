"use client";

import { useState } from "react";
import type { PriceOption } from "./catalog";
import { displayPrice, parsePrice } from "./price-state";

export function PriceInput({ option, product, saved, draft, onEdit }: {
  option: PriceOption; product: string; saved: number; draft?: string; onEdit: (value: string) => void;
}) {
  const [focused, setFocused] = useState(false);
  const price = draft === undefined ? saved : parsePrice(draft);
  const invalid = price === null;
  const id = `price-${option.id}`;
  return (
    <div className={`rounded-lg border p-3 ${draft === undefined ? "border-[var(--panel-border)]" : "border-brand-200 bg-[var(--panel-highlight)]"}`}>
      <div className="flex flex-col items-start gap-2 sm:flex-row sm:items-center sm:justify-between">
        <label htmlFor={id} className="inline-flex min-w-0 max-w-full items-center gap-2 font-semibold">
          {option.color && <span aria-hidden="true" className="size-4 shrink-0 rounded-full border border-surface-950/40" style={{ backgroundColor: option.color }} />}
          <span className="sr-only">قیمت {product}، </span><span className="[overflow-wrap:anywhere]">{option.label}</span>
        </label>
        <div className="flex w-full max-w-64 shrink-0 items-center gap-2 rounded-lg border border-surface-950/45 bg-neutral-0 px-3 focus-within:outline-2">
          <input
            id={id} type="text" inputMode="numeric" dir="ltr" autoComplete="off"
            className="min-h-12 w-full min-w-0 scroll-mb-28 bg-transparent text-right font-semibold tabular-nums outline-none"
            aria-invalid={invalid} aria-describedby={invalid ? `${id}-error` : `${id}-unit`}
            value={focused ? (draft ?? String(saved)) : price === null ? (draft ?? "") : displayPrice(price)}
            onFocus={(event) => {
              setFocused(true);
              const input = event.currentTarget;
              requestAnimationFrame(() => { if (document.activeElement === input) input.select(); });
            }}
            onBlur={() => setFocused(false)}
            onChange={(event) => onEdit(event.target.value)}
          />
          <span id={`${id}-unit`}>تومان</span>
        </div>
      </div>
      {draft !== undefined && <p className="mt-1 text-[var(--panel-muted)]">قیمت قبلی {displayPrice(saved)} تومان</p>}
      {invalid && <p id={`${id}-error`} className="mt-1 font-semibold text-red-800">یک مبلغ صحیح و مثبت به تومان وارد کنید.</p>}
    </div>
  );
}
