"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { authService } from "@/lib/auth";
import { UserProfile } from "@/lib/types";
import { BookOpen, LogOut, MessageSquare, Shield, User } from "lucide-react";
import { useRouter } from "next/navigation";

export default function Navbar() {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    async function loadUser() {
      try {
        const u = await authService.getCurrentUser();
        setUser(u);
      } catch {
        setUser(null);
      } finally {
        setLoading(false);
      }
    }
    loadUser();
  }, []);

  const handleLogout = async () => {
    try {
      await authService.signOut();
    } finally {
      setUser(null);
      router.replace("/login");
    }
  };

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/90 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="w-10 h-10 rounded-xl bg-indigo-600 flex items-center justify-center text-white shadow-md shadow-indigo-200 group-hover:scale-105 transition-transform">
            <BookOpen className="w-5 h-5" />
          </div>
          <div>
            <span className="font-bold text-xl text-slate-900 tracking-tight flex items-center gap-1.5">
              Campus<span className="text-indigo-600">RAG</span>
            </span>
            <span className="block text-[10px] text-slate-400 font-medium -mt-1 uppercase tracking-wider">
              College AI Assistant
            </span>
          </div>
        </Link>

        <nav className="flex items-center gap-3 sm:gap-4">
          {!loading && (
            <>
              {user ? (
                <>
                  <Link
                    href="/chat"
                    className="flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-slate-700 hover:text-indigo-600 transition-colors"
                  >
                    <MessageSquare className="w-4 h-4" />
                    <span>Chat</span>
                  </Link>

                  {user.role === "admin" && (
                    <Link
                      href="/admin/dashboard"
                      className="flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-purple-700 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors border border-purple-200"
                    >
                      <Shield className="w-4 h-4" />
                      <span>Admin</span>
                    </Link>
                  )}

                  <div className="flex items-center gap-2 pl-2 border-l border-slate-200">
                    <div className="text-right hidden sm:block">
                      <p className="text-xs font-semibold text-slate-800">{user.full_name}</p>
                      <p className="text-[10px] text-slate-400 capitalize">{user.role}</p>
                    </div>
                    <button
                      onClick={handleLogout}
                      title="Logout"
                      className="p-2 text-slate-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                    >
                      <LogOut className="w-4 h-4" />
                    </button>
                  </div>
                </>
              ) : (
                <>
                  <Link
                    href="/login"
                    className="px-4 py-2 text-sm font-semibold text-slate-700 hover:text-indigo-600 transition-colors"
                  >
                    Sign In
                  </Link>
                  <Link
                    href="/register"
                    className="px-4 py-2 text-sm font-semibold text-white bg-indigo-600 hover:bg-indigo-700 rounded-lg shadow-sm shadow-indigo-200 transition-all hover:shadow-md"
                  >
                    Get Started
                  </Link>
                </>
              )}
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
