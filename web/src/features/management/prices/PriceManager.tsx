"use client";

import Image from "next/image";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ConfirmationDialog } from "../ConfirmationDialog";
import { catalog, categories } from "./catalog";
import { PriceInput } from "./PriceInput";
import { displayPrice, editPrice, savePrices, searchKey } from "./price-state";

const initialPrices = Object.fromEntries(catalog.flatMap(({ options }) => options.map(({ id, price }) => [id, price])));
const discardMessage = "تغییرات قیمت ذخیره نشده‌اند. از این صفحه خارج می‌شوید؟";

export function PriceManager() {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [saved, setSaved] = useState(initialPrices);
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [dialog, setDialog] = useState<{ type: "save" } | { type: "discard"; href: string } | null>(null);
  const [notice, setNotice] = useState("");
  const count = Object.keys(drafts).length;
  const candidate = count ? savePrices(saved, drafts) : null;
  const dirty = count > 0;
  const shown = catalog.filter((product) =>
    (!category || product.category === category) && searchKey(product.name).includes(searchKey(query)));
  const changes = catalog.flatMap((product) =>
    product.options.filter((option) => option.id in drafts).map((option) => ({ product, option })));

  useEffect(() => {
    if (!dirty) return;
    function beforeUnload(event: BeforeUnloadEvent) {
      event.preventDefault();
      event.returnValue = "";
    }
    function onLink(event: MouseEvent) {
      if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      const link = event.target instanceof Element ? event.target.closest("a[href]") : null;
      if (!(link instanceof HTMLAnchorElement) || link.target || link.hasAttribute("download")) return;
      const url = new URL(link.href);
      if (url.origin !== location.origin || url.pathname === location.pathname ||
          !(url.pathname === "/management" || url.pathname.startsWith("/management/"))) return;
      event.preventDefault();
      event.stopPropagation();
      setDialog({ type: "discard", href: url.pathname + url.search + url.hash });
    }
    function onHistory(event: Event) {
      const navigation = event as Event & { navigationType: string; destination: { url: string } };
      if (navigation.navigationType === "traverse" && navigation.cancelable &&
          new URL(navigation.destination.url).pathname !== location.pathname &&
          !window.confirm(discardMessage)) event.preventDefault();
    }
    const navigation = (window as Window & { navigation?: EventTarget }).navigation;
    window.addEventListener("beforeunload", beforeUnload);
    document.addEventListener("click", onLink, true);
    navigation?.addEventListener("navigate", onHistory);
    return () => {
      window.removeEventListener("beforeunload", beforeUnload);
      document.removeEventListener("click", onLink, true);
      navigation?.removeEventListener("navigate", onHistory);
    };
  }, [dirty]);

  return (
    <div className="space-y-4">
      <p className="rounded-lg bg-[var(--panel-green-tint)] p-3 text-[var(--panel-muted)]">
        نسخه آزمایشی. قیمت‌ها به سرور ارسال نمی‌شوند و با بارگذاری دوباره صفحه به مقدار اولیه برمی‌گردند.
      </p>
      <div>
        <label htmlFor="management-product-search" className="font-semibold">جستجوی محصول</label>
        <input id="management-product-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)}
          className="mt-1 min-h-12 w-full rounded-lg border border-surface-950/45 bg-neutral-0 px-3 focus-visible:outline-2"
          placeholder="مثلاً گل داوودی" />
      </div>
      <fieldset>
        <legend className="mb-1 font-semibold">دسته محصولات</legend>
        <div className="grid grid-cols-2 gap-2 sm:flex sm:flex-wrap">
          {["", ...categories].map((value) => (
            <button type="button" key={value} aria-pressed={category === value} onClick={() => setCategory(value)}
              className="min-h-12 rounded-lg border border-[var(--panel-border)] bg-neutral-0 px-3 font-semibold aria-pressed:border-surface-950 aria-pressed:bg-brand-100">
              {value || "همه محصولات"}
            </button>
          ))}
        </div>
      </fieldset>
      {shown.length === 0 && <p role="status" className="rounded-lg bg-neutral-0 p-4">محصولی پیدا نشد. نام دیگری جستجو کنید یا دسته را تغییر دهید.</p>}
      <ul className="space-y-3">
        {shown.map((product) => (
          <li key={product.id} className="space-y-3 rounded-xl border border-[var(--panel-border)] bg-neutral-0 p-3 sm:p-4">
            <div className="flex items-center gap-3">
              <Image src={`/images/products/${product.image}.webp`} alt="" width={56} height={56}
                className="size-14 shrink-0 rounded-lg object-cover" />
              <div>
                <h2 className="text-heading-section">{product.name}</h2>
                <p className="text-[var(--panel-muted)]">{product.category}</p>
              </div>
            </div>
            <div className="space-y-2">
              {product.options.map((option) => (
                <PriceInput key={option.id} option={option} product={product.name} saved={saved[option.id]}
                  draft={drafts[option.id]} onEdit={(value) => {
                    setNotice("");
                    setDrafts((current) => editPrice(current, option.id, value, saved[option.id]));
                  }} />
              ))}
            </div>
          </li>
        ))}
      </ul>
      <div className="sticky bottom-[calc(var(--panel-nav-height)+env(safe-area-inset-bottom))] z-[5] space-y-2 rounded-xl border border-[var(--panel-border)] bg-neutral-0 p-3 shadow-sm lg:bottom-0">
        <p role="status" className="empty:hidden text-surface-950">{notice}</p>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p aria-live="polite" className="font-semibold">{displayPrice(count)} قیمت تغییر کرده</p>
          <button type="button" disabled={!candidate} onClick={() => setDialog({ type: "save" })}
            className="min-h-12 w-full rounded-lg bg-brand-100 px-4 font-bold disabled:bg-[var(--panel-green-tint)] disabled:text-[var(--panel-muted)] sm:w-auto">
            ذخیره تغییرات قیمت
          </button>
        </div>
      </div>
      {dialog?.type === "save" && candidate && (
        <ConfirmationDialog title="تأیید تغییر قیمت‌ها" description="قیمت‌های تغییر داده‌شده را بررسی و تأیید کنید."
          confirmLabel="تأیید و ذخیره" onCancel={() => setDialog(null)} onConfirm={() => {
            setSaved(candidate);
            setDrafts({});
            setDialog(null);
            setNotice("تغییرات قیمت در نسخه آزمایشی ذخیره شد.");
          }}>
          <ul className="mt-3 max-h-[40dvh] divide-y divide-[var(--panel-border)] overflow-y-auto rounded-lg border border-[var(--panel-border)]">
            {changes.map(({ product, option }) => (
              <li key={option.id} className="p-3">
                <p className="font-semibold">{product.name} — {option.label}</p>
                <p>قیمت قبلی {displayPrice(saved[option.id])} تومان</p>
                <p>قیمت جدید {displayPrice(candidate[option.id])} تومان</p>
              </li>
            ))}
          </ul>
        </ConfirmationDialog>
      )}
      {dialog?.type === "discard" && (
        <ConfirmationDialog title="تغییرات ذخیره نشده" description={discardMessage}
          confirmLabel="خروج بدون ذخیره" onCancel={() => setDialog(null)} onConfirm={() => {
            const href = dialog.href;
            setDrafts({});
            setDialog(null);
            router.push(href);
          }} />
      )}
    </div>
  );
}
