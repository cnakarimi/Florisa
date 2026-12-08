import type { Metadata } from "next";
import { mockOrders } from "@/features/management/mock-orders";
import { OrderList } from "@/features/management/OrderList";
import { PageIntro } from "@/features/management/PageIntro";

export const metadata: Metadata = { title: "سفارش‌ها | فلوریسا" };

export default function ManagementOrdersPage() {
  return (
    <div className="space-y-6">
      <PageIntro title="سفارش‌ها" description="در این نسخه می‌توانید وضعیت سفارش‌های نمونه را ببینید." />
      <section aria-labelledby="sample-orders-heading">
        <h2 id="sample-orders-heading" className="mb-3 text-heading-section">سفارش‌های نمونه</h2>
        <OrderList orders={mockOrders} />
      </section>
    </div>
  );
}
