"use client";

import CorrectAudio from "./CorrectAudio";

export default function WordsHover({
  word,
  score,
  feedback,
  status = "incorrect",
  onPlayCorrect,
}) {
  const label = status === "partial" ? "Needs work" : "Incorrect";

  return (
    <div className="absolute z-50 bottom-[calc(100%+12px)] left-1/2 -translate-x-1/2 w-[280px] bg-[#0f172a] rounded-2xl p-5 shadow-2xl animate-in fade-in zoom-in-95 duration-200">
      <div className="absolute -bottom-2 left-1/2 -translate-x-1/2 w-4 h-4 bg-[#0f172a] rotate-45 transform" />

      <div className="flex justify-between items-start mb-4 relative z-10">
        <div>
          <h4 className="text-[18px] font-bold text-white mb-1 tracking-wide">
            {word}
          </h4>
          <p className="text-[11px] font-bold text-[#94a3b8] tracking-[0.05em] uppercase">
            Score: {score}/100
          </p>
        </div>
        <div className="bg-[#501c2d] border border-[#9d174d] px-2.5 py-1 rounded-full">
          <span className="text-[#fca5a5] text-[10px] font-bold">
            {label}
          </span>
        </div>
      </div>

      <p className="text-[13px] text-[#cbd5e1] leading-relaxed mb-5 relative z-10">
        {feedback}
      </p>

      <div className="relative z-10">
        <CorrectAudio onClick={onPlayCorrect} />
      </div>
    </div>
  );
}
