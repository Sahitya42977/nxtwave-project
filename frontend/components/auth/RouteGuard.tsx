"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { authService } from "@/lib/auth";
import { UserRole } from "@/lib/types";

export default function RouteGuard({ children, requiredRole }: { children: React.ReactNode; requiredRole?: UserRole }) {
  const [checking, setChecking] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    let active = true;
    authService.getCurrentUser().then((user) => {
      if (!active) return;
      if (!user) router.replace(`/login?next=${encodeURIComponent(pathname)}`);
      else if (requiredRole && user.role !== requiredRole) router.replace(user.role === "admin" ? "/admin/dashboard" : "/chat");
      else setChecking(false);
    }).catch(() => router.replace("/login"));
    return () => { active = false; };
  }, [pathname, requiredRole, router]);

  if (checking) return <div className="flex-1 flex items-center justify-center p-8 text-sm text-slate-500">Checking your session...</div>;
  return <>{children}</>;
}
