import { supabase } from "./supabase";
import { UserProfile } from "./types";

export const authService = {
  async getCurrentSession() {
    const { data, error } = await supabase.auth.getSession();
    if (error) throw error;
    return data.session;
  },

  async getCurrentUser(): Promise<UserProfile | null> {
    const { data: authData, error: authError } = await supabase.auth.getUser();
    if (authError || !authData.user) return null;

    // Fetch role & details from profiles table
    try {
      const { data: profile, error: profileError } = await supabase
        .from("profiles")
        .select("*")
        .eq("id", authData.user.id)
        .single();

      if (profile && !profileError) {
        return profile as UserProfile;
      }
    } catch {
      // Fallback from auth metadata if profiles row is not queried yet
    }

    return {
      id: authData.user.id,
      email: authData.user.email || "",
      full_name: authData.user.user_metadata?.full_name || authData.user.email?.split("@")[0] || "User",
      role: (authData.user.user_metadata?.role as "student" | "admin") || "student",
    };
  },

  async signOut() {
    return await supabase.auth.signOut();
  }
};
