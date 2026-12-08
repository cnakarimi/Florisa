import { Settings } from "lucide-react";
import type { Metadata } from "next";
import { PageIntro } from "@/features/management/PageIntro";
import { Placeholder } from "@/features/management/Placeholder";

export const metadata: Metadata = { title: "بیشتر | فلوریسا" };

export default function ManagementMorePage() {
  return (
    <div className="space-y-6">
      <PageIntro title="بیشتر" description="اطلاعات و تنظیمات فروشگاه فلوریسا" />
      <Placeholder
        icon={<Settings size={24} />}
        heading="تنظیمات فروشگاه"
        description="امکان مدیریت اطلاعات و تنظیمات فروشگاه در مرحله بعد اضافه می‌شود."
        back={{ href: "/management", label: "بازگشت به خانه" }}
      />
    </div>
  );
}
