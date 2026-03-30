"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import DashboardSidebar from "@/components/protectroutes/SideBar";
import MobileBottomNav from "@/components/protectroutes/MobileBottomNav";
import { useIELTSListening } from "@/hooks/useIELTSListening";
import { useAuth } from "@/store/authStore";
import {
  Headphones,
  Sparkles,
  Clock3,
  BookOpenText,
  ClipboardList,
  CheckCircle2,
  CircleAlert,
  RefreshCcw,
  Music2,
  Volume2,
} from "lucide-react";

const initialPreferences = {
  topic: "travel",
  difficulty: "easy",
  accent: "neutral",
  speed: "normal",
  vocabulary_level: "simple",
  question_count: 5,
  duration_target_sec: 120,
};

function formatAttemptTime(value) {
  if (!value) return "Recently";
  return new Date(value).toLocaleString();
}

export default function IELTSPage() {
  const { user } = useAuth();
  const {
    history,
    historyLoading,
    generateExercise,
    generating,
    generatedExercise,
    generatedAnswerToken,
    generateError,
    submitExercise,
    submitting,
    submitResult,
    submitError,
    playConversationAudio,
    playingAudio,
    audioError,
  } = useIELTSListening();

  const [preferences, setPreferences] = useState(initialPreferences);
  const [answers, setAnswers] = useState({});

  const activeExercise = generatedExercise;

  const [audioInfo, setAudioInfo] = useState({
    playsUsed: 0,
    playLimit: 0,
    audioUrl: null,
  });
  const audioRef = useRef(null);
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);

  useEffect(() => {
    if (!audioInfo.audioUrl || !audioRef.current) {
      return;
    }

    const player = audioRef.current;
    player.pause();
    player.src = audioInfo.audioUrl;
    player.currentTime = 0;
    const playback = player.play();
    if (playback?.catch) {
      playback.catch(() => {
        setIsAudioPlaying(false);
      });
    }
  }, [audioInfo.audioUrl]);

  const handlePlayAudio = async () => {
    if (!activeExercise) return;
    try {
      const playback = await playConversationAudio({ exerciseId: activeExercise.id });
      setAudioInfo({
        playsUsed: playback.plays_used || 0,
        playLimit: playback.play_limit || 0,
        audioUrl: playback.audio_url || null,
      });
    } catch (error) {
      if (error?.status === 429) {
        setAudioInfo((current) => ({
          ...current,
          playsUsed: current.playLimit || current.playsUsed,
        }));
      }
      // Error state surface via audioError
    }
  };

  const audioLimit = audioInfo.playLimit;
  const audioLeft = Math.max(0, audioLimit - audioInfo.playsUsed);
  const canPlayAudio = audioLimit > 0 && audioLeft > 0 && !playingAudio && !isAudioPlaying;
  const activeSubmitResult =
    submitResult?.exercise_id && submitResult.exercise_id === activeExercise?.id
      ? submitResult
      : null;

  const canSubmit = useMemo(() => {
    if (!activeExercise) return false;
    return activeExercise.questions.every((question) =>
      String(answers[question.id] || "").trim()
    );
  }, [activeExercise, answers]);

  const handleGenerate = async () => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.removeAttribute("src");
    }
    setIsAudioPlaying(false);
    setAnswers({});
    setAudioInfo({ playsUsed: 0, playLimit: 0, audioUrl: null });
    const payload = await generateExercise(preferences);
    setAudioInfo({
      playsUsed: payload?.exercise?.audio?.plays_used || 0,
      playLimit: payload?.exercise?.audio?.play_limit || 0,
      audioUrl: null,
    });
  };

  const handleSubmit = async () => {
    if (!activeExercise) return;
    await submitExercise({
      exerciseId: activeExercise.id,
      answerToken: generatedAnswerToken,
      answers: activeExercise.questions.map((question) => ({
        question_id: question.id,
        answer: String(answers[question.id] || "").trim(),
      })),
    });
  };

  return (
    <div className="flex min-h-screen" style={{ background: "#f5f6ff" }}>
      <DashboardSidebar />

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 border-b bg-white/90 px-4 py-4 backdrop-blur sm:px-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.28em] text-[#7f88a3]">
                IELTS Practice
              </p>
              <h1 className="mt-1 text-2xl font-extrabold tracking-tight text-[#252c42] sm:text-3xl">
                Listening Practice Studio
              </h1>
              <p className="mt-1 max-w-2xl text-sm text-[#66708d]">
                Practice mode only for now. Generate a personalized listening
                conversation, answer the questions, and build a score history.
              </p>
            </div>

            <div className="flex items-center gap-2 rounded-2xl border border-[#e3e7f3] bg-[#f8f9fe] px-3 py-2 text-sm text-[#4a40e0]">
              <Headphones className="h-4 w-4" />
              {user?.email || "Practice Mode"}
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 pb-28 sm:p-5 sm:pb-28 lg:p-6 lg:pb-6">
          <div className="mx-auto grid max-w-7xl gap-6 xl:grid-cols-[340px_minmax(0,1fr)]">
            <section className="space-y-5">
              <div className="rounded-3xl border border-[#dde2f0] bg-white p-5 shadow-[0_18px_40px_rgba(70,79,120,0.08)]">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-[#4a40e0]" />
                  <h2 className="text-sm font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                    Preferences
                  </h2>
                </div>

                <div className="mt-5 space-y-4">
                  <Field label="Topic">
                    <input
                      value={preferences.topic}
                      onChange={(event) =>
                        setPreferences((current) => ({
                          ...current,
                          topic: event.target.value,
                        }))
                      }
                      className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      placeholder="travel, work, college, shopping..."
                    />
                  </Field>

                  <div className="grid grid-cols-2 gap-3">
                    <Field label="Difficulty">
                      <select
                        value={preferences.difficulty}
                        onChange={(event) =>
                          setPreferences((current) => ({
                            ...current,
                            difficulty: event.target.value,
                          }))
                        }
                        className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      >
                        <option value="easy">Easy</option>
                        <option value="medium">Medium</option>
                        <option value="hard">Hard</option>
                      </select>
                    </Field>

                    <Field label="Accent">
                      <select
                        value={preferences.accent}
                        onChange={(event) =>
                          setPreferences((current) => ({
                            ...current,
                            accent: event.target.value,
                          }))
                        }
                        className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      >
                        <option value="neutral">Neutral</option>
                        <option value="british">British</option>
                        <option value="australian">Australian</option>
                        <option value="american">American</option>
                      </select>
                    </Field>
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <Field label="Speed">
                      <select
                        value={preferences.speed}
                        onChange={(event) =>
                          setPreferences((current) => ({
                            ...current,
                            speed: event.target.value,
                          }))
                        }
                        className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      >
                        <option value="slow">Slow</option>
                        <option value="normal">Normal</option>
                        <option value="fast">Fast</option>
                      </select>
                    </Field>

                    <Field label="Vocabulary">
                      <select
                        value={preferences.vocabulary_level}
                        onChange={(event) =>
                          setPreferences((current) => ({
                            ...current,
                            vocabulary_level: event.target.value,
                          }))
                        }
                        className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      >
                        <option value="simple">Simple</option>
                        <option value="moderate">Moderate</option>
                        <option value="advanced">Advanced</option>
                      </select>
                    </Field>
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <Field label="Questions">
                      <select
                        value={preferences.question_count}
                        onChange={(event) =>
                          setPreferences((current) => ({
                            ...current,
                            question_count: Number(event.target.value),
                          }))
                        }
                        className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      >
                        <option value={4}>4</option>
                        <option value={5}>5</option>
                        <option value={6}>6</option>
                      </select>
                    </Field>

                    <Field label="Duration">
                      <select
                        value={preferences.duration_target_sec}
                        onChange={(event) =>
                          setPreferences((current) => ({
                            ...current,
                            duration_target_sec: Number(event.target.value),
                          }))
                        }
                        className="h-11 w-full rounded-2xl border border-[#dce2f1] bg-[#f7f8fc] px-3 text-sm text-[#252c42] outline-none"
                      >
                        <option value={90}>90 sec</option>
                        <option value={105}>105 sec</option>
                        <option value={120}>120 sec</option>
                      </select>
                    </Field>
                  </div>

                  <button
                    type="button"
                    onClick={handleGenerate}
                    disabled={generating}
                    className="flex h-12 w-full items-center justify-center gap-2 rounded-2xl bg-[#4a40e0] text-sm font-bold text-white shadow-[0_18px_32px_rgba(74,64,224,0.24)] transition hover:-translate-y-px hover:bg-[#4037cf] disabled:opacity-60"
                  >
                    {generating ? (
                      <>
                        <RefreshCcw className="h-4 w-4 animate-spin" />
                        Generating Exercise...
                      </>
                    ) : (
                      <>
                        <Sparkles className="h-4 w-4" />
                        Generate Listening Practice
                      </>
                    )}
                  </button>

                  {generateError ? (
                    <InlineError text={generateError.message || "Failed to generate exercise"} />
                  ) : null}
                </div>
              </div>

              <div className="rounded-3xl border border-[#dde2f0] bg-white p-5 shadow-[0_18px_40px_rgba(70,79,120,0.08)]">
                <div className="flex items-center gap-2">
                  <BookOpenText className="h-4 w-4 text-[#2d7ef7]" />
                  <h2 className="text-sm font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                    Attempt History
                  </h2>
                </div>

                <div className="mt-4 space-y-3">
                  {historyLoading ? (
                    <p className="text-sm text-[#7f88a3]">Loading history...</p>
                  ) : history.length ? (
                    history.map((attempt) => (
                      <div
                        key={attempt.id}
                        className="rounded-2xl border border-[#e5e9f4] bg-[#f8f9fe] px-4 py-3"
                      >
                        <div className="flex items-center justify-between gap-3">
                          <p className="text-sm font-semibold text-[#2a3147]">
                            {attempt.score_percent}%
                          </p>
                          <span className="rounded-full bg-[#e8e7ff] px-2 py-1 text-[11px] font-bold text-[#4a40e0]">
                            {attempt.correct_answers}/{attempt.total_questions}
                          </span>
                        </div>
                        <p className="mt-2 text-xs text-[#7f88a3]">
                          {attempt.feedback_summary}
                        </p>
                        <p className="mt-2 text-[11px] text-[#9aa1b8]">
                          {formatAttemptTime(attempt.completed_at)}
                        </p>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-[#7f88a3]">
                      No saved attempts yet. Generate one practice set to get
                      started.
                    </p>
                  )}
                </div>
              </div>
            </section>

            <section className="space-y-5">
              {!activeExercise ? (
                <div className="rounded-[32px] border border-dashed border-[#cfd7ea] bg-white/70 p-10 text-center shadow-[0_18px_40px_rgba(70,79,120,0.06)]">
                  <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-[#edf0ff] text-[#4a40e0]">
                    <Headphones className="h-8 w-8" />
                  </div>
                  <h2 className="mt-5 text-2xl font-extrabold text-[#252c42]">
                    Generate a practice conversation
                  </h2>
                  <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-[#66708d]">
                    Pick your topic and difficulty on the left. The page will
                    create a practice-mode IELTS listening conversation with two
                    voices in MP3, then let you answer the comprehension
                    questions from listening only.
                  </p>
                </div>
            ) : (
              <>
                <div className="rounded-3xl border border-[#dde2f0] bg-white p-5 shadow-[0_18px_40px_rgba(70,79,120,0.08)] sm:p-6">
                  <div className="flex items-center gap-2">
                    <Music2 className="h-4 w-4 text-[#4a40e0]" />
                    <h2 className="text-sm font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                      Conversation Audio
                    </h2>
                  </div>

                  <p className="mt-2 text-sm text-[#66708d]">
                    Hear the generated IELTS dialogue as an MP3. Each tap on
                    Listen consumes one full attempt ({audioLimit || 3} total
                    attempts when audio is available).
                  </p>

                  <div className="mt-4 flex flex-wrap items-center gap-3">
                    <button
                      type="button"
                      onClick={handlePlayAudio}
                      disabled={!canPlayAudio}
                      className="flex h-12 items-center gap-2 rounded-2xl border border-[#dce2f1] bg-white px-4 text-sm font-bold text-[#252c42] transition hover:border-[#b8c0dd] hover:bg-[#f5f6ff] disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      {playingAudio ? (
                        <>
                          <Volume2 className="h-4 w-4 animate-pulse text-[#4a40e0]" />
                          Preparing audio...
                        </>
                      ) : (
                        <>
                          <Volume2 className="h-4 w-4 text-[#4a40e0]" />
                          {audioLimit ? "Listen to conversation" : "Audio unavailable"}
                        </>
                      )}
                    </button>

                    <div className="text-xs uppercase tracking-[0.2em] text-[#7f88a3]">
                      {audioLimit ? (
                        <p className="text-sm font-semibold text-[#252c42]">{`${audioLeft} listen${
                          audioLeft === 1 ? "" : "s"
                        } left`}</p>
                      ) : (
                        <p className="text-sm font-semibold text-[#252c42]">
                          Audio not ready yet
                        </p>
                      )}
                      <p className="mt-1 text-[11px] font-semibold text-[#7f88a3]">
                        After all listens are used, regenerate to get a new
                        conversation.
                      </p>
                    </div>
                  </div>

                  <audio
                    ref={audioRef}
                    className="hidden"
                    preload="none"
                    onPlay={() => setIsAudioPlaying(true)}
                    onPause={() => setIsAudioPlaying(false)}
                    onEnded={() => setIsAudioPlaying(false)}
                  />

                  {audioInfo.audioUrl ? (
                    <p className="mt-4 text-sm font-semibold text-[#252c42]">
                      {isAudioPlaying
                        ? "Conversation is playing now..."
                        : "Last listen completed. Tap Listen again to use another attempt."}
                    </p>
                  ) : null}

                  {audioError ? (
                    <div className="mt-4">
                      <InlineError
                        text={audioError.message || "Unable to load the audio right now"}
                      />
                    </div>
                  ) : null}
                </div>

                <div className="rounded-3xl border border-[#dde2f0] bg-white p-5 shadow-[0_18px_40px_rgba(70,79,120,0.08)] sm:p-6">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <p className="text-xs font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                          Conversation Brief
                        </p>
                        <h2 className="mt-1 text-2xl font-extrabold text-[#252c42]">
                          {activeExercise.title}
                        </h2>
                        <p className="mt-2 text-sm text-[#66708d]">
                          {activeExercise.setting}
                        </p>
                      </div>

                      <div className="flex flex-wrap gap-2">
                        <MetaPill icon={<Clock3 className="h-3.5 w-3.5" />}>
                          {activeExercise.duration_target_sec}s
                        </MetaPill>
                        <MetaPill icon={<ClipboardList className="h-3.5 w-3.5" />}>
                          {activeExercise.questions.length} questions
                        </MetaPill>
                        <MetaPill icon={<Sparkles className="h-3.5 w-3.5" />}>
                          {activeExercise.generated_by}
                        </MetaPill>
                      </div>
                    </div>

                    <div className="mt-6 rounded-3xl bg-[#f8f9fe] p-4 sm:p-5">
                      {activeSubmitResult ? (
                        <div>
                          <p className="text-xs font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                            Transcript (Unlocked)
                          </p>
                          <div className="mt-3 space-y-3">
                            {activeExercise.script.map((turn, index) => {
                              const speaker =
                                activeExercise.speakers.find(
                                  (item) => item.id === turn.speaker_id
                                ) || activeExercise.speakers[0];

                              const isPrimary = index % 2 === 0;
                              return (
                                <div
                                  key={`${turn.speaker_id}-${index}`}
                                  className={`rounded-2xl px-4 py-3 ${
                                    isPrimary
                                      ? "border border-[#e3e7f3] bg-white"
                                      : "bg-[#eef1ff]"
                                  }`}
                                >
                                  <p className="text-[11px] font-bold uppercase tracking-[0.18em] text-[#7f88a3]">
                                    {speaker?.name} - {speaker?.role}
                                  </p>
                                  <p className="mt-2 text-sm leading-6 text-[#2a3147]">
                                    {turn.text}
                                  </p>
                                </div>
                              );
                            })}
                          </div>
                        </div>
                      ) : (
                        <>
                          <p className="text-sm leading-6 text-[#4b5472]">
                            The transcript unlocks after you submit this test.
                            Use the MP3 above and answer from what you hear.
                          </p>
                          <div className="mt-4 flex flex-wrap gap-2">
                            {activeExercise.speakers.map((speaker) => (
                              <span
                                key={speaker.id}
                                className="rounded-full border border-[#d8dff0] bg-white px-3 py-1 text-xs font-semibold text-[#3e4865]"
                              >
                                {speaker.name} ({speaker.role})
                              </span>
                            ))}
                          </div>
                        </>
                      )}
                    </div>
                  </div>

                  <div className="rounded-3xl border border-[#dde2f0] bg-white p-5 shadow-[0_18px_40px_rgba(70,79,120,0.08)] sm:p-6">
                    <div className="flex items-center gap-2">
                      <ClipboardList className="h-4 w-4 text-[#4a40e0]" />
                      <h2 className="text-sm font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                        Questions
                      </h2>
                    </div>

                    <div className="mt-5 space-y-5">
                      {activeExercise.questions.map((question, index) => (
                        <div
                          key={question.id}
                          className="rounded-3xl border border-[#e5e9f4] bg-[#f8f9fe] p-4 sm:p-5"
                        >
                          <p className="text-[11px] font-bold uppercase tracking-[0.2em] text-[#7f88a3]">
                            Question {index + 1}
                          </p>
                          <p className="mt-2 text-base font-semibold text-[#252c42]">
                            {question.question}
                          </p>

                          {question.type === "multiple_choice" ? (
                            <div className="mt-4 grid gap-3">
                              {question.options.map((option) => {
                                const checked = answers[question.id] === option;
                                return (
                                  <label
                                    key={option}
                                    className={`flex cursor-pointer items-center gap-3 rounded-2xl border px-4 py-3 text-sm transition ${
                                      checked
                                        ? "border-[#4a40e0] bg-[#edf0ff] text-[#3128b5]"
                                        : "border-[#dce2f1] bg-white text-[#38415b]"
                                    }`}
                                  >
                                    <input
                                      type="radio"
                                      name={question.id}
                                      checked={checked}
                                      onChange={() =>
                                        setAnswers((current) => ({
                                          ...current,
                                          [question.id]: option,
                                        }))
                                      }
                                      className="h-4 w-4"
                                    />
                                    <span>{option}</span>
                                  </label>
                                );
                              })}
                            </div>
                          ) : (
                            <input
                              value={answers[question.id] || ""}
                              onChange={(event) =>
                                setAnswers((current) => ({
                                  ...current,
                                  [question.id]: event.target.value,
                                }))
                              }
                              className="mt-4 h-11 w-full rounded-2xl border border-[#dce2f1] bg-white px-3 text-sm text-[#252c42] outline-none"
                              placeholder="Type your answer"
                            />
                          )}
                        </div>
                      ))}
                    </div>

                    <div className="mt-6 flex flex-wrap items-center gap-3">
                      <button
                        type="button"
                        onClick={handleSubmit}
                        disabled={!canSubmit || submitting}
                        className="flex h-12 items-center justify-center gap-2 rounded-2xl bg-[#4a40e0] px-5 text-sm font-bold text-white transition hover:-translate-y-px hover:bg-[#4037cf] disabled:opacity-60"
                      >
                        {submitting ? (
                          <>
                            <RefreshCcw className="h-4 w-4 animate-spin" />
                            Submitting...
                          </>
                        ) : (
                          <>
                            <CheckCircle2 className="h-4 w-4" />
                            Submit Answers
                          </>
                        )}
                      </button>

                      {submitError ? (
                        <InlineError text={submitError.message || "Failed to submit answers"} />
                      ) : null}
                    </div>
                  </div>

                  {activeSubmitResult ? (
                    <div className="rounded-3xl border border-[#dde2f0] bg-white p-5 shadow-[0_18px_40px_rgba(70,79,120,0.08)] sm:p-6">
                      <div className="flex flex-wrap items-start justify-between gap-4">
                        <div>
                          <p className="text-xs font-bold uppercase tracking-[0.22em] text-[#7f88a3]">
                            Result
                          </p>
                          <h2 className="mt-1 text-3xl font-extrabold text-[#252c42]">
                            {activeSubmitResult.score_percent}%
                          </h2>
                          <p className="mt-2 text-sm text-[#66708d]">
                            {activeSubmitResult.feedback_summary}
                          </p>
                        </div>

                        <div className="rounded-2xl bg-[#edf0ff] px-4 py-3 text-right">
                          <p className="text-xs font-bold uppercase tracking-[0.18em] text-[#7f88a3]">
                            Accuracy
                          </p>
                          <p className="mt-1 text-lg font-bold text-[#4a40e0]">
                            {activeSubmitResult.correct_answers}/{activeSubmitResult.total_questions}
                          </p>
                        </div>
                      </div>

                      <div className="mt-6 grid gap-3">
                        {activeSubmitResult.results.map((result) => (
                          <div
                            key={result.question_id}
                            className={`rounded-2xl border px-4 py-4 ${
                              result.correct
                                ? "border-emerald-200 bg-emerald-50"
                                : "border-red-200 bg-red-50"
                            }`}
                          >
                            <div className="flex items-center gap-2 text-sm font-semibold">
                              {result.correct ? (
                                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                              ) : (
                                <CircleAlert className="h-4 w-4 text-red-500" />
                              )}
                              <span className="text-[#2a3147]">{result.question}</span>
                            </div>
                            <p className="mt-3 text-sm text-[#46506b]">
                              Your answer:{" "}
                              <span className="font-semibold">
                                {result.user_answer || "No answer"}
                              </span>
                            </p>
                            <p className="mt-1 text-sm text-[#46506b]">
                              Correct answer:{" "}
                              <span className="font-semibold">
                                {result.correct_answer}
                              </span>
                            </p>
                            <p className="mt-2 text-sm text-[#66708d]">
                              {result.explanation}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  ) : null}
                </>
              )}
            </section>
          </div>
        </main>
      </div>

      <MobileBottomNav />
    </div>
  );
}

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-bold uppercase tracking-[0.18em] text-[#7f88a3]">
        {label}
      </span>
      {children}
    </label>
  );
}

function MetaPill({ icon, children }) {
  return (
    <div className="flex items-center gap-1.5 rounded-full bg-[#f2f4fb] px-3 py-1.5 text-xs font-semibold text-[#5d6681]">
      {icon}
      <span>{children}</span>
    </div>
  );
}

function InlineError({ text }) {
  return (
    <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
      {text}
    </div>
  );
}
