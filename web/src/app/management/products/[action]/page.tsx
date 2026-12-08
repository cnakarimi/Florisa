import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { PageIntro } from "@/features/management/PageIntro";
import { Placeholder } from "@/features/management/Placeholder";
import { productActions } from "@/features/management/QuickActions";

type ProductActionPageProps = { params: Promise<{ action: string }> };

async function getAction(params: ProductActionPageProps["params"]) {
  const { action } = await params;
  return productActions.find(({ slug }) => slug === action) ?? notFound();
}

export async function generateMetadata({ params }: ProductActionPageProps): Promise<Metadata> {
  const { label } = await getAction(params);
  return { title: `${label} | فلوریسا` };
}

export default async function ManagementProductActionPage({ params }: ProductActionPageProps) {
  const { label, description, icon: Icon } = await getAction(params);

  return (
    <div className="space-y-6">
      <PageIntro title={label} description="مدیریت محصولات فلوریسا" />
      <Placeholder
        icon={<Icon size={24} />}
        heading="به‌زودی"
        description={description}
        back={{ href: "/management/products", label: "بازگشت به محصولات" }}
      />
    </div>
  );
}
