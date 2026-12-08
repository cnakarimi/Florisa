import { NextResponse } from "next/server";
import { isManagementEnabled } from "@/features/management/availability";

export function middleware() {
  if (!isManagementEnabled(process.env)) {
    return new NextResponse("صفحه پیدا نشد", {
      status: 404,
      headers: {
        "Content-Type": "text/plain; charset=utf-8",
        "Cache-Control": "private, no-store",
      },
    });
  }

  return NextResponse.next();
}

export const config = {
  matcher: "/management/:path*",
};
