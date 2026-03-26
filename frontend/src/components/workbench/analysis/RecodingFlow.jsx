"use client";

import { Play } from "lucide-react";

export default function RecodingFlow() {
  // Generate random heights for the static waveform
  const bars = Array.from({ length: 40 }).map((_, i) => {
    // Make first half blue-ish, second half lighter
    const isPlayed = i < 15;
    const height = Math.random() * 60 + 10;
    return { id: i, height, isPlayed };
  });

  return (
    <div className="bg-white rounded-3xl p-4 sm:p-6 shadow-[0_4px_20px_0_rgba(74,64,224,0.05)] w-full border border-slate-100 relative overflow-hidden group">
      <h3 className="text-[10px] sm:text-[12px] font-bold tracking-[0.1em] text-[#6b7280] uppercase mb-4 sm:mb-6">
        Your Recording
      </h3>

      <div className="flex items-center gap-3 sm:gap-6">
        {/* Play Button */}
        <button className="w-12 h-12 sm:w-16 sm:h-16 shrink-0 rounded-full bg-gradient-to-br from-[#4a40e0] to-[#6448b2] flex items-center justify-center shadow-lg shadow-indigo-200 transition-transform hover:scale-105 active:scale-95 group-hover:shadow-indigo-300">
          <Play className="w-5 h-5 sm:w-6 sm:h-6 text-white ml-1 fill-white" />
        </button>

        {/* Waveform Visualization */}
        <div className="flex-1 flex items-end gap-[2px] sm:gap-[3px] h-10 sm:h-16 overflow-hidden">
          {bars.map((bar) => (
            <div
              key={bar.id}
              className={`w-1 sm:w-1.5 rounded-full transition-all duration-300 hover:opacity-80 cursor-pointer ${
                bar.isPlayed ? "bg-[#5c4fff]" : "bg-[#e0e7ff]"
              }`}
              style={{ height: `${bar.height}%` }}
            />
          ))}
        </div>

        {/* Timestamp */}
        <div className="flex flex-col items-end shrink-0 pl-1 sm:pl-4">
          <span className="text-[14px] sm:text-[18px] font-bold text-[#4a40e0]">
            0:04
          </span>
          <span className="text-[10px] sm:text-[12px] font-medium text-[#94a3b8]">
            / 0:12
          </span>
        </div>
      </div>
    </div>
  );
}
