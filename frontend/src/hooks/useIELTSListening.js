"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api";
import { useAuth } from "@/store/authStore";

export function useIELTSListening() {
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const userId = user?.id;

  const historyQuery = useQuery({
    queryKey: ["ielts-listening-history", userId],
    enabled: Boolean(userId),
    queryFn: async () => {
      const data = await apiGet(`/ielts/listening/history/${userId}`);
      return data?.exercises || [];
    },
  });

  const generateMutation = useMutation({
    mutationFn: async (preferences) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost("/ielts/listening/generate", {
        user_id: userId,
        preferences,
      });
    },
  });

  const submitMutation = useMutation({
    mutationFn: async ({ exerciseId, answerToken, answers }) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost("/ielts/listening/submit", {
        user_id: userId,
        exercise_id: exerciseId,
        answer_token: answerToken || null,
        answers,
      });
    },
    onSuccess: async () => {
      await queryClient.invalidateQueries({
        queryKey: ["ielts-listening-history", userId],
      });
    },
  });

  const playAudioMutation = useMutation({
    mutationFn: async ({ exerciseId }) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost(`/ielts/listening/${exerciseId}/audio/play`, {
        user_id: userId,
      });
    },
  });

  const fetchExercise = async (exerciseId) => {
    if (!userId) throw new Error("User is not authenticated");
    return apiGet(`/ielts/listening/${exerciseId}?user_id=${userId}`);
  };

  return {
    userId,
    history: historyQuery.data || [],
    historyLoading: historyQuery.isLoading,
    historyError: historyQuery.error || null,
    generateExercise: generateMutation.mutateAsync,
    generating: generateMutation.isPending,
    generatedExercise: generateMutation.data?.exercise || null,
    generatedAnswerToken: generateMutation.data?.answer_token || null,
    generateError: generateMutation.error || null,
    submitExercise: submitMutation.mutateAsync,
    submitting: submitMutation.isPending,
    submitResult: submitMutation.data || null,
    submitError: submitMutation.error || null,
    playConversationAudio: playAudioMutation.mutateAsync,
    playingAudio: playAudioMutation.isPending,
    audioPlaybackData: playAudioMutation.data || null,
    audioError: playAudioMutation.error || null,
    fetchExercise,
  };
}
