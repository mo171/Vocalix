"use client";

import { Volume2 } from "lucide-react";

export default function CorrectAudio({ onClick }) {
  return (
    <button
      onClick={onClick}
      className="w-full bg-[#5c4fff] hover:bg-[#4a40e0] text-white rounded-xl py-3 px-4 flex items-center justify-center gap-2 transition-all duration-200 shadow-md shadow-indigo-900/20 active:scale-95 group"
    >
      <Volume2 className="w-4 h-4 text-white group-hover:scale-110 transition-transform" />
      <span className="text-[13px] font-bold">Play Correct</span>
    </button>
  );
}
