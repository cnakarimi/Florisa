import { ChevronRight } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";

export function Placeholder({
  icon,
  heading,
  description,
  back,
}: {
  icon: ReactNode;
  heading: string;
  description: string;
  back: { href: string; label: string };
}) {
  return (
    <section className="rounded-2xl border border-[var(--panel-border)] bg-neutral-0 p-5 sm:p-7">
      <span className="grid size-12 place-items-center rounded-lg bg-[var(--panel-highlight)]" aria-hidden="true">
        {icon}
      </span>
      <h2 className="mt-4 text-heading-section">{heading}</h2>
      <p className="mt-1 text-[var(--panel-muted)]">{description}</p>
      <Link
        href={back.href}
        className="mt-5 inline-flex min-h-14 items-center gap-2 rounded-lg bg-[var(--panel-green-tint)] px-4 font-bold hover:bg-[var(--panel-highlight)]"
      >
        <ChevronRight size={20} aria-hidden="true" />
        {back.label}
      </Link>
    </section>
  );
}
