"use client";

import { useEffect, useRef, type ReactNode } from "react";

export function ConfirmationDialog({ title, description, children, confirmLabel, onCancel, onConfirm }: {
  title: string; description: string; children?: ReactNode; confirmLabel: string;
  onCancel: () => void; onConfirm: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current!;
    const previous = document.activeElement;
    dialog.showModal();
    return () => {
      dialog.close();
      if (previous instanceof HTMLElement) previous.focus();
    };
  }, []);

  return (
    <dialog
      ref={ref}
      aria-labelledby="management-confirm-title"
      aria-describedby="management-confirm-description"
      className="m-auto max-h-[85dvh] w-[calc(100%-2rem)] max-w-lg overflow-auto rounded-2xl bg-neutral-0 p-4 text-surface-950 backdrop:bg-surface-950/65 sm:p-6"
      onCancel={(event) => { event.preventDefault(); onCancel(); }}
    >
      <h2 id="management-confirm-title" className="text-heading-section">{title}</h2>
      <p id="management-confirm-description" className="mt-1 text-[var(--panel-muted)]">{description}</p>
      {children}
      <div className="mt-4 flex flex-wrap justify-end gap-2">
        <button autoFocus type="button" className="min-h-12 rounded-lg border px-4 font-semibold" onClick={onCancel}>انصراف</button>
        <button type="button" className="min-h-12 rounded-lg bg-brand-100 px-4 font-bold" onClick={onConfirm}>{confirmLabel}</button>
      </div>
    </dialog>
  );
}
