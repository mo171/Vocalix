"use client";

import { useQuery } from "@tanstack/react-query";
import { apiRequest } from "@/lib/api";

/**
 * Fetches a tutor session report and polls every 3s while generation is still in progress.
 */
export function useSessionReport(sessionId) {
  const query = useQuery({
    queryKey: ["session-report", sessionId],
    enabled: Boolean(sessionId),
    queryFn: async () => {
      return apiRequest("GET", `/reports/${sessionId}`, undefined, {
        allowStatuses: [202],
      });
    },
    refetchInterval: (queryState) => {
      const status = queryState.state.data?.status;
      return status === 202 ? 3000 : false;
    },
  });

  const response = query.data;
  const isGenerating = response?.status === 202;

  return {
    report: response?.status === 200 ? response.data : null,
    isLoading: query.isLoading,
    isGenerating,
    isError: query.isError,
    error: query.error,
    isEmpty: !query.isLoading && !query.isError && !isGenerating && !response?.data,
    refetch: query.refetch,
  };
}
