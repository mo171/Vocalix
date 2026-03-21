"use client";

import { useEffect, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api";
import { useAuth } from "@/store/authStore";

/**
 * Handles workbench recording state, analysis request, and polling until processing completes.
 */
export function useWorkbench(recordingId = null) {
  const { user } = useAuth();
  const userId = user?.id;

  const [selectedTaskId, setSelectedTaskId] = useState(null);
  const [recordingStatus, setRecordingStatus] = useState("idle");
  const [result, setResult] = useState(null);

  const recordingQuery = useQuery({
    queryKey: ["workbench-recording", recordingId],
    enabled: Boolean(recordingId),
    queryFn: () => apiGet(`/workbench/${recordingId}`),
    refetchInterval: (queryState) => {
      const status = queryState.state.data?.status;
      return status && status !== "processed" ? 2000 : false;
    },
  });

  useEffect(() => {
    if (recordingId && recordingQuery.data) {
      setResult(recordingQuery.data);
      setRecordingStatus(
        recordingQuery.data.status === "processed" ? "recorded" : "analyzing"
      );
    }
  }, [recordingId, recordingQuery.data]);

  const analyzeMutation = useMutation({
    mutationFn: async (payload) => {
      if (!userId) throw new Error("User is not authenticated");

      setRecordingStatus("analyzing");

      return apiPost("/workbench/analyze", {
        user_id: userId,
        task_id: selectedTaskId,
        ...payload,
      });
    },
  });

  useEffect(() => {
    const recordingId = analyzeMutation.data?.recording_id;
    if (!recordingId) return;

    let stop = false;
    let timeoutId;

    const poll = async () => {
      try {
        const data = await apiGet(`/workbench/${recordingId}`);
        if (stop) return;

        if (data?.status === "processed") {
          setResult(data);
          setRecordingStatus("recorded");
          return;
        }

        timeoutId = setTimeout(poll, 2000);
      } catch (error) {
        if (!stop) {
          console.error("Workbench polling failed", error);
          setRecordingStatus("recorded");
        }
      }
    };

    timeoutId = setTimeout(poll, 1000);

    return () => {
      stop = true;
      if (timeoutId) clearTimeout(timeoutId);
    };
  }, [analyzeMutation.data?.recording_id]);

  return {
    selectedTaskId,
    setSelectedTaskId,
    recordingStatus,
    setRecordingStatus,
    result: result || recordingQuery.data || null,
    isAnalyzing: analyzeMutation.isPending || recordingStatus === "analyzing",
    isFetchingResult: recordingQuery.isLoading || recordingQuery.isFetching,
    analyzeRecording: analyzeMutation.mutateAsync,
    error: analyzeMutation.error || recordingQuery.error,
    isError: analyzeMutation.isError || recordingQuery.isError,
    isEmpty:
      !analyzeMutation.isPending &&
      !recordingQuery.isLoading &&
      !result &&
      !recordingQuery.data,
  };
}
