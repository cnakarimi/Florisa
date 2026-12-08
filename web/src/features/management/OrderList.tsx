import { ReceiptText } from "lucide-react";
import { cn } from "@/lib/cn";
import { formatToman, toPersianDigits } from "@/utils/persian";
import type { ManagementOrder } from "./mock-orders";

const statuses = {
  new: { label: "جدید", background: "bg-[var(--panel-highlight)]" },
  preparing: { label: "در حال آماده‌سازی", background: "bg-[var(--panel-green-tint)]" },
  sent: { label: "ارسال‌شده", background: "bg-[var(--panel-background)]" },
} satisfies Record<ManagementOrder["status"], { label: string; background: string }>;

export function OrderList({ orders }: { orders: readonly ManagementOrder[] }) {
  return (
    <ul className="divide-y divide-[var(--panel-border)] rounded-2xl border border-[var(--panel-border)] bg-neutral-0">
      {orders.map((order) => {
        const status = statuses[order.status];

        return (
          <li
            key={order.number}
            className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-x-3 px-3 py-3.5 sm:px-5"
          >
            <div className="flex min-w-0 items-center gap-3">
              <span className="hidden size-11 shrink-0 place-items-center rounded-lg bg-[var(--panel-green-tint)] min-[360px]:grid">
                <ReceiptText size={20} aria-hidden="true" />
              </span>
              <div className="min-w-0">
                <p className="font-semibold tabular-nums">سفارش <bdi dir="ltr">{toPersianDigits(order.number)}</bdi></p>
                <p className="break-words text-[var(--panel-muted)]">{order.product}</p>
              </div>
            </div>
            <div className="flex flex-col items-end gap-1">
              <p className="font-semibold whitespace-nowrap tabular-nums">
                <bdi dir="rtl">{formatToman(order.totalToman)}</bdi>
              </p>
              <span className={cn("rounded-md px-2 py-0.5 text-sm font-medium", status.background)}>
                {status.label}
              </span>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
