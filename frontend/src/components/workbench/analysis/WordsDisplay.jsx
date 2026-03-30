"use client";

import { useState } from "react";
import WordsHover from "./WordsHover";

export default function WordsDisplay({ wordScores = [] }) {
  const [hoveredWord, setHoveredWord] = useState(null);
  const words = Array.isArray(wordScores) ? wordScores : [];

  return (
    <div className="bg-white rounded-3xl p-6 sm:p-8 shadow-[0_4px_20px_0_rgba(74,64,224,0.05)] w-full border border-slate-100 flex flex-col justify-center mt-4 sm:mt-6 min-h-[120px] sm:min-h-[160px]">
      {words.length ? (
        <div className="flex flex-wrap items-center justify-center gap-x-3 sm:gap-x-6 gap-y-6 w-full max-w-[100%] mx-auto relative px-2 sm:px-4">
          {words.map((word, index) => {
            const isCorrect = word.status === "correct";
            const isPartial = word.status === "partial";
            const feedback = word.tip || "Keep practicing this word for a cleaner sound.";
            const wordTone = isCorrect
              ? "text-[#5c4fff]"
              : isPartial
                ? "text-amber-600 border-b-2 border-amber-500"
                : "text-[#e11d48] border-b-2 border-[#e11d48]";

            return (
              <div
                key={`${word.word}-${index}`}
                className="group relative flex flex-col items-center"
                onMouseEnter={() => setHoveredWord(index)}
                onMouseLeave={() => setHoveredWord(null)}
                onClick={() => setHoveredWord((prev) => (prev === index ? null : index))}
              >
                {!isCorrect && hoveredWord === index ? (
                  <WordsHover
                    word={word.word}
                    score={word.score}
                    feedback={feedback}
                    status={word.status}
                    onPlayCorrect={() => {}}
                  />
                ) : null}

                <span
                  className={`text-[20px] sm:text-[28px] font-medium transition-transform duration-200 cursor-pointer hover:-translate-y-1 ${wordTone}`}
                >
                  {word.word}
                </span>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="text-center text-sm text-slate-500">
          Word-level pronunciation feedback will appear here after analysis finishes.
        </div>
      )}
    </div>
  );
}
