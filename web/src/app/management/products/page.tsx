import type { Metadata } from "next";
import { PageIntro } from "@/features/management/PageIntro";
import { QuickActions } from "@/features/management/QuickActions";

export const metadata: Metadata = { title: "محصولات | فلوریسا" };

export default function ManagementProductsPage() {
  return (
    <div className="space-y-6">
      <PageIntro title="محصولات" description="برای آشنایی با بخش‌های مدیریت محصولات، یکی از گزینه‌ها را انتخاب کنید." />
      <section aria-labelledby="product-actions-heading">
        <h2 id="product-actions-heading" className="mb-3 text-heading-section">مدیریت محصولات</h2>
        <QuickActions />
      </section>
    </div>
  );
}
