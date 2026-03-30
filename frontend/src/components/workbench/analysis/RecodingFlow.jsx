"use client";

import { useRef, useState } from "react";
import { Pause, Play } from "lucide-react";

const waveHeights = [18, 26, 34, 20, 42, 28, 48, 22, 36, 18, 32, 40, 24, 34, 18, 28, 38, 26, 20, 30, 16, 36, 28, 18, 34, 24, 30, 20, 36, 18];

export default function RecodingFlow({ audioUrl, transcript, targetSentence }) {
  const [isPlaying, setIsPlaying] = useState(false);
  const audioRef = useRef(null);

  const togglePlayback = async () => {
    if (!audioRef.current || !audioUrl) return;

    if (isPlaying) {
      audioRef.current.pause();
      setIsPlaying(false);
      return;
    }

    try {
      await audioRef.current.play();
      setIsPlaying(true);
    } catch {
      setIsPlaying(false);
    }
  };

  return (
    <div className="bg-white rounded-3xl p-4 sm:p-6 shadow-[0_4px_20px_0_rgba(74,64,224,0.05)] w-full border border-slate-100 relative overflow-hidden group">
      <h3 className="text-[10px] sm:text-[12px] font-bold tracking-[0.1em] text-[#6b7280] uppercase mb-4 sm:mb-6">
        Your Recording
      </h3>

      <div className="flex items-center gap-3 sm:gap-6">
        <button
          onClick={togglePlayback}
          disabled={!audioUrl}
          className="w-12 h-12 sm:w-16 sm:h-16 shrink-0 rounded-full bg-gradient-to-br from-[#4a40e0] to-[#6448b2] flex items-center justify-center shadow-lg shadow-indigo-200 transition-transform hover:scale-105 active:scale-95 group-hover:shadow-indigo-300 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isPlaying ? (
            <Pause className="w-5 h-5 sm:w-6 sm:h-6 text-white fill-white" />
          ) : (
            <Play className="w-5 h-5 sm:w-6 sm:h-6 text-white ml-1 fill-white" />
          )}
        </button>

        <div className="flex-1 flex items-end gap-[2px] sm:gap-[3px] h-10 sm:h-16 overflow-hidden">
          {waveHeights.map((height, index) => (
            <div
              key={`${height}-${index}`}
              className={`w-1 sm:w-1.5 rounded-full transition-all duration-300 ${
                isPlaying && index < Math.ceil(waveHeights.length * 0.45)
                  ? "bg-[#5c4fff]"
                  : "bg-[#e0e7ff]"
              }`}
              style={{ height: `${height}%` }}
            />
          ))}
        </div>

        <div className="flex flex-col items-end shrink-0 pl-1 sm:pl-4">
          <span className="text-[12px] sm:text-[14px] font-bold text-[#4a40e0]">
            {audioUrl ? (isPlaying ? "Playing" : "Ready") : "Unavailable"}
          </span>
          <span className="text-[10px] sm:text-[12px] font-medium text-[#94a3b8] text-right">
            {audioUrl ? "Replay your uploaded recording" : "Audio unavailable"}
          </span>
        </div>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl bg-[#f8f9fe] px-4 py-3">
          <p className="text-[10px] font-bold uppercase tracking-[0.1em] text-[#94a3b8]">
            Target
          </p>
          <p className="mt-1 text-sm font-semibold text-[#1e293b]">
            {targetSentence || "No target sentence available."}
          </p>
        </div>
        <div className="rounded-2xl bg-[#f8f9fe] px-4 py-3">
          <p className="text-[10px] font-bold uppercase tracking-[0.1em] text-[#94a3b8]">
            Transcript
          </p>
          <p className="mt-1 text-sm font-semibold text-[#1e293b]">
            {transcript || "Transcript pending."}
          </p>
        </div>
      </div>

      {audioUrl ? (
        <audio
          ref={audioRef}
          src={audioUrl}
          onEnded={() => setIsPlaying(false)}
          className="hidden"
        />
      ) : null}
    </div>
  );
}
