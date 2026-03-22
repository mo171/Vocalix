"use client";

import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiRequest } from "@/lib/api";

/**
 * Fetches a tutor session report and polls every 3s while generation is still in progress.
 */
export function useSessionReport(sessionId, vapiCallId = null) {
  const query = useQuery({
    queryKey: ["session-report", sessionId, vapiCallId],
    enabled: Boolean(sessionId),
    queryFn: async () => {
      let resolvedSessionId = sessionId;
      try {
        const params = new URLSearchParams();
        params.set("route_session_id", sessionId);
        if (vapiCallId) {
          params.set("vapi_call_id", vapiCallId);
        }
        const resolveResp = await apiGet(`/sessions/resolve?${params.toString()}`);
        if (resolveResp?.resolved_session_id) {
          resolvedSessionId = resolveResp.resolved_session_id;
        }
        console.info("[REPORT_UI] session resolve response", {
          routeSessionId: sessionId,
          vapiCallId,
          resolvedSessionId,
        });
      } catch (resolveError) {
        console.error("[REPORT_UI] session resolve failed", {
          routeSessionId: sessionId,
          vapiCallId,
          error: resolveError?.message,
        });
      }

      console.info("[REPORT_UI] fetching report", {
        routeSessionId: sessionId,
        vapiCallId,
        resolvedSessionId,
      });
      const response = await apiRequest("GET", `/reports/${resolvedSessionId}`, undefined, {
        allowStatuses: [202],
      });
      console.info("[REPORT_UI] report fetch response", {
        routeSessionId: sessionId,
        vapiCallId,
        resolvedSessionId,
        status: response?.status,
      });
      return {
        ...response,
        requestedSessionId: sessionId,
        resolvedSessionId,
      };
    },
    refetchInterval: (queryState) => {
      const status = queryState.state.data?.status;
      if (status === 202) {
        console.info("[REPORT_UI] report still processing, polling in 3000ms", {
          sessionId,
        });
      }
      return status === 202 ? 3000 : false;
    },
  });

  useEffect(() => {
    if (query.error) {
      console.error("[REPORT_UI] report fetch error", {
        sessionId,
        message: query.error?.message,
        status: query.error?.status,
        data: query.error?.data,
      });
    }
  }, [query.error, sessionId]);

  const response = query.data;
  const isGenerating = response?.status === 202;

  return {
    report: response?.status === 200 ? response.data : null,
    resolvedSessionId: response?.resolvedSessionId || sessionId,
    isLoading: query.isLoading,
    isGenerating,
    isError: query.isError,
    error: query.error,
    isEmpty: !query.isLoading && !query.isError && !isGenerating && !response?.data,
    refetch: query.refetch,
  };
}
