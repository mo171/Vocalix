"use client";

import { useState } from "react";
import WordsHover from "./WordsHover";

const sentenceData = [
  { id: 1, text: "The", correct: true },
  {
    id: 2,
    text: "weather",
    correct: false,
    score: 42,
    feedback:
      "Your 'th' sounded like 't'. Place your tongue between your teeth for this sound.",
  },
  { id: 3, text: "is", correct: true },
  { id: 4, text: "very", correct: true },
  { id: 5, text: "pleasant", correct: true },
  { id: 6, text: "today", correct: true },
];

export default function WordsDisplay() {
  const [hoveredWord, setHoveredWord] = useState(null);

  return (
    <div className="bg-white rounded-3xl p-6 sm:p-8 shadow-[0_4px_20px_0_rgba(74,64,224,0.05)] w-full border border-slate-100 flex flex-col justify-center mt-4 sm:mt-6 min-h-[120px] sm:min-h-[160px]">
      {/* Words Sentence Line */}
      <div className="flex flex-wrap items-center justify-center gap-x-3 sm:gap-x-6 gap-y-6 w-full max-w-[100%] mx-auto relative px-2 sm:px-4">
        {sentenceData.map((word) => (
          <div
            key={word.id}
            className="group relative flex flex-col items-center"
            onMouseEnter={() => setHoveredWord(word.id)}
            onMouseLeave={() => setHoveredWord(null)}
          >
            {/* Hover Tooltip - Only show if incorrect and hovered */}
            {!word.correct && hoveredWord === word.id && (
              <WordsHover
                word={word.text}
                score={word.score}
                feedback={word.feedback}
                onPlayCorrect={() => console.log("Playing correct audio")}
              />
            )}

            {/* The Word */}
            <span
              className={`text-[20px] sm:text-[28px] font-medium transition-transform duration-200 cursor-pointer ${
                word.correct
                  ? "text-[#5c4fff] hover:-translate-y-1"
                  : "text-[#e11d48] border-b-2 border-[#e11d48] hover:-translate-y-1"
              }`}
            >
              {word.text}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
