"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api";
import { useAuth } from "@/store/authStore";

/**
 * Handles workbench analysis requests and loading previously saved recordings.
 */
export function useWorkbench(recordingId = null) {
  const { user } = useAuth();
  const userId = user?.id;

  const recordingQuery = useQuery({
    queryKey: ["workbench-recording", recordingId],
    enabled: Boolean(recordingId),
    queryFn: () => apiGet(`/workbench/${recordingId}`),
    refetchInterval: (queryState) => {
      const status = queryState.state.data?.status;
      return status === "pending" ? 2000 : false;
    },
  });

  const analyzeMutation = useMutation({
    mutationFn: async (payload) => {
      if (!userId) throw new Error("User is not authenticated");

      return apiPost("/workbench/analyze", {
        user_id: userId,
        ...payload,
      });
    },
  });

  const result = recordingQuery.data || analyzeMutation.data || null;
  const recordingStatus =
    result?.status ||
    (analyzeMutation.isError ? "error" : analyzeMutation.isPending ? "analyzing" : "idle");

  return {
    recordingStatus,
    result,
    isAnalyzing: analyzeMutation.isPending || recordingStatus === "pending",
    isFetchingResult: recordingQuery.isLoading || recordingQuery.isFetching,
    analyzeRecording: analyzeMutation.mutateAsync,
    latestRecordingId:
      analyzeMutation.data?.recording_id ||
      recordingQuery.data?.recording_id ||
      recordingId ||
      null,
    error: analyzeMutation.error || recordingQuery.error,
    isError: analyzeMutation.isError || recordingQuery.isError,
    isEmpty:
      !analyzeMutation.isPending &&
      !recordingQuery.isLoading &&
      !result &&
      !recordingQuery.data,
  };
}
