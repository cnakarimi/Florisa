import { ChevronLeft, ClipboardList } from "lucide-react";
import Link from "next/link";
import { mockOrders } from "@/features/management/mock-orders";
import { OrderList } from "@/features/management/OrderList";
import { PageIntro } from "@/features/management/PageIntro";
import { QuickActions } from "@/features/management/QuickActions";
import { toPersianDigits } from "@/utils/persian";

const newOrderCount = mockOrders.filter((order) => order.status === "new").length;
const recentOrders = mockOrders.slice(0, 3);

export default function ManagementHomePage() {
  return (
    <div className="space-y-5 md:space-y-8">
      <PageIntro title="سلام، روز بخیر" description="امروز چه کاری انجام می‌دهیم؟" />

      <section
        aria-labelledby="new-orders-heading"
        className="flex flex-col gap-3 rounded-2xl bg-action-secondary px-4 py-3 text-neutral-0 sm:flex-row sm:items-center sm:justify-between sm:gap-4 sm:px-6 sm:py-5"
      >
        <div className="flex items-center gap-3 sm:gap-4">
          <span className="grid size-14 shrink-0 place-items-center rounded-xl bg-brand-100/15 text-brand-100">
            <ClipboardList size={28} aria-hidden="true" />
          </span>
          <div>
            <h2 id="new-orders-heading" className="text-heading-section leading-6">سفارش‌های جدید</h2>
            <p className="text-[2rem] leading-tight font-bold text-brand-100">
              {toPersianDigits(newOrderCount)}{" "}سفارش
            </p>
            <p className="text-base leading-6">در انتظار بررسی</p>
          </div>
        </div>
        <Link
          href="/management/orders"
          className="inline-flex min-h-14 items-center justify-center gap-2 rounded-lg bg-brand-100 px-4 text-base font-semibold text-surface-950 hover:bg-brand-200 focus-visible:outline-white"
        >
          مشاهده سفارش‌ها
          <ChevronLeft size={20} aria-hidden="true" />
        </Link>
      </section>

      <section aria-labelledby="quick-actions-heading">
        <h2 id="quick-actions-heading" className="mb-3 text-heading-section">دسترسی سریع</h2>
        <QuickActions showProducts />
      </section>

      <section aria-labelledby="recent-orders-heading">
        <div className="mb-1 flex flex-wrap items-center justify-between gap-x-3 md:mb-2">
          <h2 id="recent-orders-heading" className="text-heading-section">سفارش‌های اخیر</h2>
          <Link
            href="/management/orders"
            className="inline-flex min-h-12 items-center gap-1 rounded-md px-2 font-semibold hover:bg-[var(--panel-highlight)]"
          >
            همه سفارش‌ها
            <ChevronLeft size={18} aria-hidden="true" />
          </Link>
        </div>
        <OrderList orders={recentOrders} />
      </section>
    </div>
  );
}
