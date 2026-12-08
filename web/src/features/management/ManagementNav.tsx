"use client";

import { ClipboardList, House, Menu, Package } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import styles from "./management.module.css";

const destinations = [
  { href: "/management", label: "خانه", icon: House },
  { href: "/management/orders", label: "سفارش‌ها", icon: ClipboardList },
  { href: "/management/products", label: "محصولات", icon: Package },
  { href: "/management/more", label: "بیشتر", icon: Menu },
] as const;

export function ManagementNav() {
  const pathname = usePathname().replace(/\/$/, "");

  return (
    <nav className={styles.nav} aria-label="ناوبری پنل مدیریت">
      <ul className={styles.navList}>
        {destinations.map(({ href, label, icon: Icon }) => {
          const isCurrent = pathname === href;
          const isInSection =
            href !== "/management" && pathname.startsWith(`${href}/`);

          return (
            <li key={href}>
              <Link
                href={href}
                className={styles.navLink}
                aria-current={isCurrent ? "page" : isInSection ? "location" : undefined}
              >
                <Icon size={24} aria-hidden="true" />
                <span>{label}</span>
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
