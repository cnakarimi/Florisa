import { ChevronLeft, Layers3, LayoutGrid, PackagePlus, Tag, type LucideIcon } from "lucide-react";
import Link from "next/link";

export const productActions = [
  {
    slug: "prices",
    label: "تغییر قیمت",
    icon: Tag,
    description: "امکان تغییر قیمت محصولات فروشگاه در این بخش اضافه می‌شود.",
  },
  {
    slug: "inventory",
    label: "مدیریت موجودی",
    icon: Layers3,
    description: "امکان بررسی و به‌روزرسانی موجودی محصولات در این بخش اضافه می‌شود.",
  },
  {
    slug: "add",
    label: "افزودن محصول",
    icon: PackagePlus,
    description: "فرم افزودن گل یا گیاه جدید به فروشگاه در این بخش قرار می‌گیرد.",
  },
] as const;

export function QuickActions({ showProducts = false }: { showProducts?: boolean }) {
  const links: { href: string; label: string; icon: LucideIcon }[] = productActions.map(({ slug, label, icon }) => ({
    href: `/management/products/${slug}`,
    label,
    icon,
  }));

  if (showProducts) {
    links.push({ href: "/management/products", label: "مدیریت محصولات", icon: LayoutGrid });
  }

  return (
    <ul className="grid auto-rows-fr grid-cols-2 gap-3 lg:grid-cols-4">
      {links.map(({ href, label, icon: Icon }) => (
        <li key={href} className="min-w-0">
          <Link
            href={href}
            className="flex h-full min-h-24 touch-manipulation flex-col items-start justify-between gap-2 rounded-xl border border-[var(--panel-border)] bg-neutral-0 p-3 text-start hover:border-brand-200 hover:bg-[var(--panel-highlight)] active:bg-brand-100 sm:min-h-26 sm:p-4"
          >
            <span className="flex w-full items-center justify-between gap-2" aria-hidden="true">
              <span className="grid size-10 shrink-0 place-items-center rounded-lg bg-[var(--panel-green-tint)]">
                <Icon size={22} />
              </span>
              <ChevronLeft className="shrink-0" size={18} />
            </span>
            <span className="text-base leading-6 font-semibold">{label}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
