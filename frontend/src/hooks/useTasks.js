"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPatch } from "@/lib/api";
import { useAuth } from "@/store/authStore";

/**
 * Loads today's tasks and exposes a complete-task mutation with cache refresh.
 */
export function useTasks() {
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const userId = user?.id;

  const tasksQuery = useQuery({
    queryKey: ["tasks", "today", userId],
    queryFn: () => apiGet(`/tasks/today?user_id=${userId}`),
    enabled: Boolean(userId),
  });

  const completeMutation = useMutation({
    mutationFn: async (taskId) => {
      if (!taskId) throw new Error("taskId is required");
      return apiPatch(`/tasks/${taskId}/complete`, {});
    },
    onSuccess: async () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", "today", userId] });
      await tasksQuery.refetch();
    },
  });

  return {
    tasks: Array.isArray(tasksQuery.data) ? tasksQuery.data : tasksQuery.data?.tasks || [],
    isLoading: tasksQuery.isLoading,
    isError: tasksQuery.isError,
    error: tasksQuery.error,
    isEmpty:
      !tasksQuery.isLoading &&
      !tasksQuery.isError &&
      (Array.isArray(tasksQuery.data)
        ? tasksQuery.data.length === 0
        : !(tasksQuery.data?.tasks || []).length),
    completeTask: completeMutation.mutateAsync,
    completing: completeMutation.isPending,
    xpReward: completeMutation.data?.xp_reward || null,
    refetch: tasksQuery.refetch,
  };
}
