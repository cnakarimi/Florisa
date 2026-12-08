import type { Metadata, Viewport } from "next";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import type { ReactNode } from "react";
import { ManagementShell } from "@/features/management/ManagementShell";
import { isManagementEnabled } from "@/features/management/availability";

export const metadata: Metadata = {
  title: "پنل مدیریت | فلوریسا",
  description: "پنل مدیریت آزمایشی فلوریسا",
  robots: { index: false, follow: false },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#ffffff",
};

export default async function ManagementLayout({ children }: { children: ReactNode }) {
  await connection();

  if (!isManagementEnabled(process.env)) {
    notFound();
  }

  return <ManagementShell>{children}</ManagementShell>;
}
