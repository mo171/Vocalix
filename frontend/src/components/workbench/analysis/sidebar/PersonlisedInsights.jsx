"use client";

import { Lightbulb, Gauge } from "lucide-react";

export default function PersonlisedInsights() {
  return (
    <div className="w-full mt-6">
      <h3 className="text-[12px] font-bold tracking-[0.1em] text-[#6b7280] uppercase mb-4">
        Personalized Insights
      </h3>

      <div className="flex flex-col gap-4">
        {/* Insight Card 1 */}
        <div className="bg-white rounded-2xl p-5 border-l-4 border-[#9d174d] shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1 cursor-pointer group">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-8 h-8 rounded-full bg-[#fdf2f8] flex items-center justify-center text-[#9d174d] group-hover:scale-110 transition-transform">
              <Lightbulb size={16} strokeWidth={2.5} />
            </div>
            <h4 className="text-[14px] font-bold text-[#1e293b]">
              Practice 'th' sound
            </h4>
          </div>
          <p className="text-[13px] text-[#64748b] leading-relaxed mb-3">
            You tended to replace 'th' with 't' in 3 instances during this
            session.
          </p>
          <button className="text-[13px] font-semibold text-[#4f46e5] hover:text-[#4338ca] transition-colors flex items-center gap-1 group/btn">
            Go to exercise
            <span className="transform transition-transform group-hover/btn:translate-x-1">
              →
            </span>
          </button>
        </div>

        {/* Insight Card 2 */}
        <div className="bg-white rounded-2xl p-5 border-l-4 border-[#3b82f6] shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1 cursor-pointer group">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-8 h-8 rounded-full bg-[#eff6ff] flex items-center justify-center text-[#3b82f6] group-hover:scale-110 transition-transform">
              <Gauge size={16} strokeWidth={2.5} />
            </div>
            <h4 className="text-[14px] font-bold text-[#1e293b]">
              Pacing Improvement
            </h4>
          </div>
          <p className="text-[13px] text-[#64748b] leading-relaxed">
            Your speaking rate increased by 15% compared to yesterday. Keep it
            up!
          </p>
        </div>

        {/* Buttons matching Image 2 */}
        <div className="mt-4 flex flex-col gap-3">
          <button className="w-full bg-[#4f46e5] hover:bg-[#4338ca] text-white py-3.5 rounded-xl font-bold transition-all shadow-md shadow-indigo-200 active:scale-95 text-[14px]">
            Practice Again
          </button>

          <button className="w-full bg-white hover:bg-slate-50 text-[#1e293b] border border-slate-200 py-3.5 rounded-xl font-bold transition-all active:scale-95 text-[14px] shadow-sm">
            Try Another Sentence
          </button>

          <button className="w-full text-[#4f46e5] hover:text-[#4338ca] font-bold py-2 mt-1 transition-colors text-[14px]">
            Go to Daily Tasks
          </button>
        </div>
      </div>
    </div>
  );
}
