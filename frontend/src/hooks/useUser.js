"use client";

import { useEffect, useState } from "react";
import { apiPost } from "@/lib/api";
import { useAuth } from "@/store/authStore";

/**
 * Exposes auth state and syncs the authenticated Supabase user with backend user records.
 */
export function useUser() {
  const { user, isAuthenticated, loading } = useAuth();
  const [synced, setSynced] = useState(false);
  const [syncError, setSyncError] = useState(null);

  useEffect(() => {
    let isMounted = true;

    async function syncUser() {
      if (!isAuthenticated || !user?.id) {
        if (isMounted) setSynced(false);
        return;
      }

      try {
        await apiPost("/auth/sync", {
          user_id: user.id,
          email: user.email,
        });

        if (isMounted) setSyncError(null);
        if (isMounted) setSynced(true);
      } catch (error) {
        if (isMounted) setSynced(false);
        if (isMounted) setSyncError(error);
        console.error("Failed to sync user", error);
      }
    }

    syncUser();

    return () => {
      isMounted = false;
    };
  }, [isAuthenticated, user?.id, user?.email]);

  return {
    user,
    isAuthenticated,
    loading,
    synced,
    error: syncError,
    isEmpty: !loading && !isAuthenticated,
  };
}
