import type { Metadata } from "next";
import { PageIntro } from "@/features/management/PageIntro";
import { PriceManager } from "@/features/management/prices/PriceManager";

export const metadata: Metadata = { title: "مدیریت قیمت‌ها | فلوریسا" };

export default function ManagementPricesPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <PageIntro title="مدیریت قیمت‌ها" description="قیمت محصولات را مشاهده و ویرایش کنید." />
      <PriceManager />
    </div>
  );
}
