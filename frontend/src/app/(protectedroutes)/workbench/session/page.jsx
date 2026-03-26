"use client";

import React from "react";
import SideBar from "@/components/protectroutes/SideBar";
import MobileBottomNav from "@/components/protectroutes/MobileBottomNav";

// Components
import SidebarRight from "@/components/workbench/analysis/sidebar/Sidebar";
import RecodingFlow from "@/components/workbench/analysis/RecodingFlow";
import SpeechPerformaceTimline from "@/components/workbench/analysis/SpeechPerformaceTimline";
import WordsDisplay from "@/components/workbench/analysis/WordsDisplay";

export default function SessionAnalysisPage() {
  return (
    <div className="flex h-screen bg-[#f8f9fe]">
      {/* Main Layout Area */}
      <main className="flex-1 flex flex-col lg:flex-row h-full overflow-y-auto overflow-x-hidden w-full relative pb-20 lg:pb-0">
        {/* Center Content (Expands to fill available space) */}
        <div className="flex-1 flex flex-col p-6 lg:p-10 lg:pl-12 w-full min-w-0">
          <div className="mb-8 shrink-0">
            <h1
              className="text-[32px] font-bold text-[#1e293b] tracking-tight mb-1 font-display"
              style={{ fontFamily: "Inter, sans-serif" }}
            >
              Session Analysis
            </h1>
            <p className="text-[14px] text-[#6b7280] font-medium tracking-wide">
              Recording ID: #VX-9921 • June 12, 2024
            </p>
          </div>

          {/* Analysis modules */}
          <div className="flex flex-col gap-6 w-full shrink-0">
            <RecodingFlow />
            <SpeechPerformaceTimline />
            <WordsDisplay />
          </div>
        </div>

        {/* Dynamic Sidebar (Sticks to the right side seamlessly) */}
        <div className="w-full lg:w-[400px] p-6 pr-6 lg:p-10 lg:pr-12 shrink-0 border-t lg:border-t-0 lg:border-l border-slate-200/50 bg-[#f8f9fe]">
          <SidebarRight />
        </div>
      </main>

      {/* Mobile Nav */}
      <div className="md:hidden">
        <MobileBottomNav />
      </div>
    </div>
  );
}
