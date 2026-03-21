"use client";

import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import { useAuth } from "@/store/authStore";

/**
 * Fetches a user's dashboard summary from backend and keeps it cached for 60 seconds.
 */
export function useDashboard() {
  const { user } = useAuth();
  const userId = user?.id;

  const query = useQuery({
    queryKey: ["dashboard", userId],
    queryFn: () => apiGet(`/dashboard/summary?user_id=${userId}`),
    enabled: Boolean(userId),
    staleTime: 60 * 1000,
  });

  return {
    data: query.data || null,
    isLoading: query.isLoading,
    isError: query.isError,
    error: query.error,
    isEmpty:
      !query.isLoading &&
      !query.isError &&
      (query.data == null ||
        (typeof query.data === "object" &&
          !Array.isArray(query.data) &&
          Object.keys(query.data).length === 0)),
    refetch: query.refetch,
  };
}
