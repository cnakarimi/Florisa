import Image from "next/image";
import type { ReactNode } from "react";
import { ManagementNav } from "./ManagementNav";
import styles from "./management.module.css";

export function ManagementShell({ children }: { children: ReactNode }) {
  return (
    <div className={styles.shell} data-management>
      <a href="#management-main" className={styles.skipLink}>
        رفتن به محتوای اصلی
      </a>
      <header className={styles.header}>
        <div className="flex items-center gap-3">
          <div className="grid min-h-11 w-[5.25rem] shrink-0 place-items-center rounded-lg bg-action-secondary px-2">
            <Image
              src="/images/brand/florisa-logo.svg"
              width={68}
              height={26}
              alt="فلوریسا"
              priority
            />
          </div>
          <span className="font-bold sm:text-lg">پنل مدیریت</span>
        </div>
        <span className={styles.previewLabel}>نسخه آزمایشی</span>
      </header>

      <ManagementNav />
      <main className={styles.main} id="management-main" tabIndex={-1}>
        {children}
      </main>
    </div>
  );
}
