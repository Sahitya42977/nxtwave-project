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

    const { data: profile, error: profileError } = await supabase
      .from("profiles")
      .select("id, email, full_name, role, created_at, updated_at")
      .eq("id", authData.user.id)
      .single();

    if (profileError || !profile) return null;
    return profile as UserProfile;
  },

  async signOut() {
    return await supabase.auth.signOut({ scope: "global" });
  }
};
