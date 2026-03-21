"use client";

import { useEffect, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { apiPost } from "@/lib/api";
import { useAuth } from "@/store/authStore";

/**
 * Manages onboarding step state and submit mutations for speaking, grammar, listening, and completion.
 */
export function useOnboarding() {
  const { user } = useAuth();
  const userId = user?.id;

  const [currentStep, setCurrentStep] = useState(1);
  const [answers, setAnswers] = useState({
    speaking: null,
    grammar: null,
    listening: null,
  });

  useEffect(() => {
    let isMounted = true;

    async function loadCurrentStep() {
      if (!userId) return;

      try {
        const data = await apiPost("/onboarding/start", { user_id: userId });
        if (isMounted && data?.current_step) {
          setCurrentStep(data.current_step);
        }
      } catch (error) {
        console.error("Failed to load onboarding step", error);
      }
    }

    loadCurrentStep();

    return () => {
      isMounted = false;
    };
  }, [userId]);

  const speakingMutation = useMutation({
    mutationFn: async (payload) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost("/onboarding/submit/speaking", {
        user_id: userId,
        ...payload,
      });
    },
    onSuccess: (_, variables) => {
      setAnswers((prev) => ({ ...prev, speaking: variables }));
      setCurrentStep(2);
    },
  });

  const grammarMutation = useMutation({
    mutationFn: async (payload) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost("/onboarding/submit/grammar", {
        user_id: userId,
        ...payload,
      });
    },
    onSuccess: (_, variables) => {
      setAnswers((prev) => ({ ...prev, grammar: variables }));
      setCurrentStep(3);
    },
  });

  const listeningMutation = useMutation({
    mutationFn: async (payload) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost("/onboarding/submit/listening", {
        user_id: userId,
        ...payload,
      });
    },
    onSuccess: (_, variables) => {
      setAnswers((prev) => ({ ...prev, listening: variables }));
      setCurrentStep(4);
    },
  });

  const completeMutation = useMutation({
    mutationFn: async (payload = {}) => {
      if (!userId) throw new Error("User is not authenticated");
      return apiPost("/onboarding/complete", {
        user_id: userId,
        ...payload,
      });
    },
  });

  return {
    currentStep,
    setCurrentStep,
    answers,
    setAnswers,
    submitSpeaking: speakingMutation.mutateAsync,
    submitGrammar: grammarMutation.mutateAsync,
    submitListening: listeningMutation.mutateAsync,
    completeOnboarding: completeMutation.mutateAsync,
    proficiencyLevel: completeMutation.data?.proficiency_level || null,
    loading: {
      speaking: speakingMutation.isPending,
      grammar: grammarMutation.isPending,
      listening: listeningMutation.isPending,
      complete: completeMutation.isPending,
    },
    error: {
      speaking: speakingMutation.error || null,
      grammar: grammarMutation.error || null,
      listening: listeningMutation.error || null,
      complete: completeMutation.error || null,
    },
    isEmpty:
      !answers.speaking &&
      !answers.grammar &&
      !answers.listening &&
      currentStep === 1,
  };
}
