"use client";

import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { supabase } from "@/lib/supabase";
import { useWorkbench } from "@/hooks/useWorkbench";
import { useAuth } from "@/store/authStore";
import { AnalyzingLoader, ButtonLoader } from "@/components/shared/Loaders";
import { Mic, Activity, TrendingUp, Check, RotateCcw } from "lucide-react";

// New imports
import PronunciationGraph from "@/components/workbench/PronunciationGraph";
import VocabularyGraph from "@/components/workbench/VocabularyGraph";
import ActivityGrid from "@/components/workbench/ActivityGrid";

const tasks = [
  {
    id: 1,
    category: "Pronunciation",
    categoryColor: "text-indigo-700",
    categoryBg: "bg-indigo-100",
    sentence: "The weather is very pleasant today.",
    difficulty: "Medium",
    focus: "'th' and 'v' sounds",
    xp: 30,
  },
  {
    id: 2,
    category: "Fluency",
    categoryColor: "text-fuchsia-700",
    categoryBg: "bg-fuchsia-100",
    sentence: "She went to the market yesterday morning.",
    difficulty: "Easy",
    focus: "Past tense clarity",
    xp: 20,
  },
  {
    id: 3,
    category: "Confidence",
    categoryColor: "text-emerald-700",
    categoryBg: "bg-emerald-100",
    sentence: "I would like to express my opinion about this topic.",
    difficulty: "Hard",
    focus: "Sentence flow & intonation",
    xp: 50,
  },
];

export default function WorkbenchPage() {
  const router = useRouter();
  const { user } = useAuth();
  const { analyzeRecording, isAnalyzing } = useWorkbench();
  const [selected, setSelected] = useState(null);
  const [recording, setRecording] = useState(false);
  const [recorded, setRecorded] = useState(false);
  const [recordingBlob, setRecordingBlob] = useState(null);
  const [recordingDurationMs, setRecordingDurationMs] = useState(0);
  const [submitError, setSubmitError] = useState("");
  const [submitPhase, setSubmitPhase] = useState("idle");
  const [countdown, setCountdown] = useState(3);
  const [counting, setCounting] = useState(false);
  const mediaRef = useRef(null);
  const chunksRef = useRef([]);
  const startedAtRef = useRef(null);

  const startCountdown = () => {
    if (!selected) return;
    setCounting(true);
    let c = 3;
    setCountdown(3);
    const interval = setInterval(() => {
      c -= 1;
      setCountdown(c);
      if (c === 0) {
        clearInterval(interval);
        setCounting(false);
        startRecording();
      }
    }, 1000);
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mr = new MediaRecorder(stream);
      chunksRef.current = [];
      startedAtRef.current = Date.now();
      mr.ondataavailable = (e) => chunksRef.current.push(e.data);
      mr.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        setRecordingBlob(blob);
        setRecordingDurationMs(
          startedAtRef.current ? Date.now() - startedAtRef.current : 0,
        );
        setRecorded(true);
      };
      mr.start();
      mediaRef.current = mr;
      setRecording(true);
    } catch {
      alert("Microphone access required.");
    }
  };

  const stopRecording = () => {
    mediaRef.current?.stop();
    setRecording(false);
  };

  const submitRecording = async () => {
    if (!selected || !recordingBlob || !user?.id) return;

    try {
      setSubmitError("");
      setSubmitPhase("uploading");

      const filePath = `${user.id}/workbench/${crypto.randomUUID()}.webm`;
      const upload = await supabase.storage
        .from("audio-recordings")
        .upload(filePath, recordingBlob, {
          contentType: "audio/webm",
          upsert: false,
        });

      if (upload.error) throw upload.error;

      const signed = await supabase.storage
        .from("audio-recordings")
        .createSignedUrl(filePath, 60 * 60);

      if (signed.error || !signed.data?.signedUrl) {
        throw signed.error || new Error("Unable to generate signed URL");
      }

      const selectedTask = tasks.find((t) => t.id === selected);
      setSubmitPhase("analyzing");
      const result = await analyzeRecording({
        target_sentence: selectedTask?.sentence,
        audio_url: signed.data.signedUrl,
        audio_path: filePath,
        duration_ms: Math.max(1, Math.round(recordingDurationMs)),
      });

      setSubmitPhase("ready");
      router.push(`/workbench/${result.recording_id}`);
    } catch (error) {
      setSubmitPhase("error");
      setSubmitError(error.message || "Failed to analyze recording");
    }
  };

  const isSubmitting =
    submitPhase === "uploading" ||
    submitPhase === "analyzing" ||
    isAnalyzing;
  const isUploading = submitPhase === "uploading";

  return (
    <div className="flex flex-col min-h-screen bg-slate-50">
      {/* Topbar */}
      <header className="flex items-start sm:items-center justify-between px-4 sm:px-6 py-3 sm:py-4 bg-white border-b border-slate-200/60 sticky top-0 z-10">
        <div>
          <h1 className="font-extrabold text-xl sm:text-2xl text-slate-800 tracking-tight">
            Audio Workbench
          </h1>
          <p className="text-xs sm:text-sm mt-0.5 text-slate-500">
            Select a task, record your voice, and get instant AI feedback.
          </p>
        </div>
        <div className="w-8 h-8 sm:w-9 sm:h-9 rounded-full flex items-center justify-center text-white text-xs sm:text-sm font-bold shadow-sm bg-gradient-to-br from-indigo-600 to-purple-700">
          {user?.email?.charAt(0).toUpperCase() || "P"}
        </div>
      </header>

      <main className="flex-1 p-4 sm:p-6 lg:p-8 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 max-w-[1400px] mx-auto w-full">
        {/* Left Section: Analytics Dashboard */}
        <div className="lg:col-span-7 flex flex-col gap-6">
          <div className="flex items-center gap-2 mb-2">
            <div className="p-2 bg-indigo-50 rounded-lg text-indigo-600">
              <Activity className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-800">Your Progress</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <PronunciationGraph />
            <VocabularyGraph />
          </div>

          <ActivityGrid />
        </div>

        {/* Right Section: Task Selection & Recording */}
        <div className="lg:col-span-5 flex flex-col gap-6">
          {/* Step 1 — Select task */}
          <div className="bg-white p-5 sm:p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <p className="text-xs font-bold uppercase tracking-widest text-slate-400">
                Step 1 — Choose your task
              </p>
              <span className="text-[10px] font-bold bg-slate-100 text-slate-500 px-2 py-0.5 rounded-full">
                {tasks.length} available
              </span>
            </div>

            <div className="flex flex-col gap-3 max-h-[400px] overflow-y-auto pr-1">
              {tasks.map((task) => (
                <button
                  key={task.id}
                  onClick={() => {
                    setSelected(task.id);
                    setRecorded(false);
                    setRecordingBlob(null);
                    setRecordingDurationMs(0);
                    setSubmitError("");
                    setSubmitPhase("idle");
                  }}
                  className={`flex items-start gap-3 sm:gap-4 p-4 rounded-xl text-left transition-all w-full relative overflow-hidden group border-2 ${selected === task.id ? "bg-indigo-50/10 border-indigo-600 shadow-[0_4px_20px_0_rgba(79,70,229,0.12)]" : "bg-white border-slate-200/60"}`}
                >
                  <div className="flex-1 relative z-10 w-full">
                    <div className="flex items-center gap-2 mb-2 flex-wrap">
                      <span
                        className={`text-[10px] font-bold uppercase tracking-widest px-2.5 py-1 rounded-full ${task.categoryBg} ${task.categoryColor}`}
                      >
                        {task.category}
                      </span>
                      <span className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-slate-50 text-slate-500 border border-slate-100">
                        {task.difficulty}
                      </span>
                      <span className="text-[10px] font-bold bg-emerald-50 text-emerald-500 px-2 py-0.5 rounded-md">
                        +{task.xp} XP
                      </span>
                    </div>
                    <p className="text-sm sm:text-base font-semibold italic mb-1 text-slate-800 break-words w-full">
                      {task.sentence}
                    </p>
                    <p className="text-xs text-slate-500">
                      Focus:{" "}
                      <span className="font-medium text-slate-600">
                        {task.focus}
                      </span>
                    </p>
                  </div>
                  {selected === task.id && (
                    <div className="absolute right-4 top-1/2 -translate-y-1/2 w-6 h-6 rounded-full flex items-center justify-center bg-indigo-600 shadow-sm z-10">
                      <Check
                        className="w-3.5 h-3.5 text-white"
                        strokeWidth={3}
                      />
                    </div>
                  )}
                  {/* Subtle active background glow */}
                  {selected === task.id && (
                    <div className="absolute inset-0 bg-indigo-50/10 w-full h-full z-0 pointer-events-none" />
                  )}
                </button>
              ))}
            </div>
          </div>

          {/* Step 2 — Record */}
          {selected && (
            <div className="p-5 sm:p-6 rounded-2xl flex flex-col gap-5 border border-indigo-600 bg-white shadow-[0_8px_30px_0_rgba(79,70,229,0.1)] transform transition-all duration-300 origin-top">
              <div className="flex items-center gap-2">
                <div className="w-6 h-6 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold">
                  2
                </div>
                <p className="text-xs font-bold uppercase tracking-widest text-slate-400">
                  Record your voice
                </p>
              </div>

              {/* Sentence to read */}
              <div className="p-5 rounded-xl border border-indigo-50 bg-indigo-50/30 relative overflow-hidden">
                <Mic className="absolute right-0 bottom-0 w-24 h-24 text-indigo-100 opacity-60 -mr-4 -mb-4 transform rotate-12" />
                <p className="text-base sm:text-lg font-semibold italic text-center relative z-10 text-indigo-950 break-words w-full">
                  {tasks.find((t) => t.id === selected)?.sentence}
                </p>
              </div>

              {/* Countdown overlay */}
              {counting && (
                <div className="flex items-center justify-center py-6 animate-pulse">
                  <div className="w-24 h-24 rounded-full flex items-center justify-center shadow-lg bg-indigo-50 border-4 border-indigo-600">
                    <span className="font-extrabold text-5xl text-indigo-600">
                      {countdown}
                    </span>
                  </div>
                </div>
              )}

              {submitError ? (
                <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600 flex items-center gap-2 flex-wrap">
                  <Activity className="w-4 h-4" />
                  {submitError}
                </div>
              ) : null}

              {isSubmitting ? (
                <div className="py-4">
                  <AnalyzingLoader />
                  {isUploading ? (
                    <p className="mt-3 text-center text-sm text-slate-500">
                      Uploading your recording...
                    </p>
                  ) : null}
                </div>
              ) : null}

              {/* Controls */}
              {!counting && !isSubmitting && (
                <div className="flex flex-col gap-3 mt-1">
                  {!recording && !recorded && (
                    <button
                      onClick={startCountdown}
                      className="group relative overflow-hidden flex items-center justify-center gap-3 text-sm font-bold text-white w-full py-4 rounded-xl transition-all hover:shadow-lg active:scale-[0.98] bg-gradient-to-br from-indigo-600 to-purple-700"
                    >
                      <div className="absolute inset-0 bg-white opacity-0 group-hover:opacity-10 transition-opacity" />
                      <div className="w-10 h-10 rounded-full bg-white/20 flex items-center justify-center backdrop-blur-sm shadow-sm border border-white/20">
                        <Mic className="w-6 h-6 text-white" />
                      </div>
                      <span className="text-base tracking-wide">
                        Start Recording
                      </span>
                    </button>
                  )}

                  {recording && (
                    <div className="flex flex-col gap-3">
                      <div className="flex items-center justify-center gap-3 py-2">
                        <span className="w-3 h-3 rounded-full bg-rose-500 animate-[ping_1.5s_cubic-bezier(0,0,0.2,1)_infinite]" />
                        <span className="text-base font-bold text-rose-500">
                          Recording in progress...
                        </span>
                      </div>
                      <button
                        onClick={stopRecording}
                        className="flex items-center justify-center gap-2 text-sm font-bold w-full py-3.5 rounded-xl border-2 transition-all hover:bg-slate-50 active:scale-[0.98] text-slate-800 border-slate-300"
                      >
                        <div className="w-4 h-4 rounded-sm bg-slate-800" />
                        Stop Recording
                      </button>
                    </div>
                  )}

                  {recorded && !recording && (
                    <div className="flex flex-col gap-3 animate-in slide-in-from-bottom-2 fade-in">
                      <div className="flex items-center justify-center gap-2 py-2 mb-1">
                        <div className="w-8 h-8 rounded-full bg-emerald-100 flex items-center justify-center">
                          <Check
                            className="w-4 h-4 text-emerald-600"
                            strokeWidth={3}
                          />
                        </div>
                        <span className="text-sm font-bold text-emerald-600">
                          Audio ready for analysis
                        </span>
                      </div>

                      <div className="grid grid-cols-2 gap-3">
                        <button
                          onClick={() => {
                            setRecorded(false);
                            setRecordingBlob(null);
                            setRecordingDurationMs(0);
                            setSubmitError("");
                            setSubmitPhase("idle");
                          }}
                          className="flex items-center justify-center gap-2 text-sm font-bold py-3.5 rounded-xl transition-all hover:bg-slate-100 active:scale-[0.98] border border-slate-200 text-slate-600"
                        >
                          <RotateCcw className="w-4 h-4" />
                          Try Again
                        </button>
                        <button
                          onClick={submitRecording}
                          className="flex items-center justify-center gap-2 text-sm font-bold text-white py-3.5 rounded-xl transition-all hover:shadow-lg active:scale-[0.98] bg-indigo-600 relative overflow-hidden"
                        >
                          {isAnalyzing ? <ButtonLoader /> : null}
                          Analyze Now
                          <TrendingUp className="w-4 h-4 ml-1" />
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
