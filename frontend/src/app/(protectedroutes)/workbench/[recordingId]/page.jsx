"use client";

import { useMemo } from "react";
import { useParams, useRouter } from "next/navigation";
import { format } from "date-fns";

import { useWorkbench } from "@/hooks/useWorkbench";
import { SectionLoader } from "@/components/shared/Loaders";
import WorkbenchSidebar from "@/components/workbench/analysis/WorkbenchSidebar";
import RecodingFlow from "@/components/workbench/analysis/RecodingFlow";
import SpeechPerformaceTimelineData from "@/components/workbench/analysis/SpeechPerformaceTimelineData";
import WordsDisplay from "@/components/workbench/analysis/WordsDisplay";

function formatCreatedAt(createdAt) {
  if (!createdAt) return "Recently analyzed";
  try {
    return format(new Date(createdAt), "MMM d, yyyy '|' h:mm a");
  } catch {
    return "Recently analyzed";
  }
}

export default function WorkbenchRecordingPage() {
  const params = useParams();
  const router = useRouter();
  const recordingId = Array.isArray(params?.recordingId)
    ? params.recordingId[0]
    : params?.recordingId;
  const { result, isFetchingResult, isError, error } = useWorkbench(recordingId);

  const weakWords = useMemo(
    () => (result?.word_scores || []).filter((word) => word.status !== "correct"),
    [result?.word_scores]
  );
  const scoreCards = useMemo(
    () => [
      { label: "Pronunciation", value: result?.pronunciation_score },
      { label: "Fluency", value: result?.fluency_score },
      { label: "Grammar", value: result?.grammar_score },
      { label: "Vocabulary", value: result?.vocabulary_score },
      { label: "Word Accuracy", value: result?.word_accuracy_score },
    ],
    [result]
  );

  if (isFetchingResult && !result) {
    return <SectionLoader className="min-h-screen" />;
  }

  if (isError || !result) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#f8f9fe] px-6">
        <div className="max-w-md rounded-3xl border border-red-100 bg-white p-8 text-center shadow-sm">
          <h1 className="text-2xl font-bold text-slate-900">Recording not available</h1>
          <p className="mt-3 text-sm text-slate-500">
            {error?.message || "We couldn&apos;t load this workbench recording."}
          </p>
          <button
            onClick={() => router.push("/workbench")}
            className="mt-6 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700"
          >
            Back to Workbench
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen bg-[#f8f9fe]">
      <main className="flex-1 flex flex-col lg:flex-row overflow-y-auto overflow-x-hidden w-full relative pb-20 lg:pb-0">
        <div className="flex-1 flex flex-col p-6 lg:p-10 lg:pl-12 w-full min-w-0">
          <div className="mb-8 shrink-0">
            <h1
              className="text-[32px] font-bold text-[#1e293b] tracking-tight mb-1 font-display"
              style={{ fontFamily: "Inter, sans-serif" }}
            >
              Session Analysis
            </h1>
            <p className="text-[14px] text-[#6b7280] font-medium tracking-wide">
              Recording ID: #{recordingId?.slice(0, 8)} | {formatCreatedAt(result.created_at)}
            </p>
            <p className="mt-3 max-w-2xl text-sm text-slate-600">
              Target sentence: <span className="font-semibold text-slate-800">{result.target_sentence}</span>
            </p>
            {result.status !== "processed" ? (
              <p className="mt-2 inline-flex rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-700">
                Analysis status: {result.status}
              </p>
            ) : null}
            <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {scoreCards.map((card) => (
                <div key={card.label} className="rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
                  <p className="text-[11px] font-bold uppercase tracking-[0.08em] text-slate-500">{card.label}</p>
                  <p className="mt-1 text-xl font-bold text-slate-900">
                    {typeof card.value === "number" ? Math.round(card.value) : "--"}
                    <span className="ml-1 text-sm font-semibold text-slate-500">/100</span>
                  </p>
                </div>
              ))}
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              {(result?.mti_flags || []).length ? (
                (result.mti_flags || []).map((flag) => (
                  <span key={flag} className="rounded-full bg-rose-50 px-3 py-1 text-xs font-semibold text-rose-700">
                    MTI: {flag}
                  </span>
                ))
              ) : (
                <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-600">
                  MTI: none detected
                </span>
              )}
              {(result?.weak_phonemes_detected || []).slice(0, 4).map((phoneme) => (
                <span key={phoneme} className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                  Weak phoneme: {phoneme}
                </span>
              ))}
            </div>
          </div>

          <div className="flex flex-col gap-6 w-full shrink-0">
            <RecodingFlow
              audioUrl={result.playback_url}
              transcript={result.transcript}
              targetSentence={result.target_sentence}
            />
            <SpeechPerformaceTimelineData
              wordScores={result.word_scores}
              timeAlignments={result.time_alignments}
            />
            <WordsDisplay wordScores={result.word_scores} />
          </div>
        </div>

        <div className="w-full lg:w-[400px] p-6 pr-6 lg:p-10 lg:pr-12 shrink-0 border-t lg:border-t-0 lg:border-l border-slate-200/50 bg-[#f8f9fe]">
          <WorkbenchSidebar
            overallScore={result.overall_score}
            weakWords={weakWords}
            onPracticeAgain={() => router.push("/workbench")}
            onTryAnotherSentence={() => router.push("/workbench")}
          />
        </div>
      </main>
    </div>
  );
}
