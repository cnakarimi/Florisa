import type { ReactNode } from "react";
import { AuthProvider } from "@/features/auth/hooks/AuthProvider";
import { CartProvider } from "@/features/cart/hooks/CartProvider";
import { FavoritesProvider } from "@/features/favorites/hooks/FavoritesProvider";
import { Footer } from "@/components/layout/Footer";

export default function StorefrontLayout({ children }: { children: ReactNode }) {
  return (
    <CartProvider>
      <FavoritesProvider>
        <AuthProvider>
          <div className="flex min-h-dvh min-w-0 flex-col">
            <div className="min-w-0 flex-1">{children}</div>
            <Footer />
          </div>
        </AuthProvider>
      </FavoritesProvider>
    </CartProvider>
  );
}
