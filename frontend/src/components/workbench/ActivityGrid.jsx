"use client";

import { CalendarDays } from "lucide-react";

// Generate last 20 weeks of mock contribution data (7 days * 20 weeks = 140 days)
const WEEKS = 20;
const contributionData = Array.from({ length: WEEKS * 7 }).map((_, i) => ({
  date: new Date(Date.now() - (WEEKS * 7 - i - 1) * 24 * 60 * 60 * 1000),
  count: Math.random() > 0.4 ? Math.floor(Math.random() * 5) : 0, // 0 to 4
}));

const getContributionColor = (count) => {
  if (count === 0) return "#e2e8f0"; // slate-200
  if (count === 1) return "#bbf7d0"; // green-200
  if (count === 2) return "#4ade80"; // green-400
  if (count === 3) return "#22c55e"; // green-500
  return "#15803d"; // green-700
};

export default function ActivityGrid() {
  // Group contribution data into columns (weeks) for the grid
  const gridColumns = [];
  for (let i = 0; i < contributionData.length; i += 7) {
    gridColumns.push(contributionData.slice(i, i + 7));
  }

  return (
    <div className="bg-slate-50 p-5 rounded-2xl border border-slate-200 shadow-[0_2px_12px_rgba(74,64,224,0.06)] flex flex-col gap-4 transition-shadow hover:shadow-md mt-2 md:mt-0">
      <div className="flex justify-between items-center mb-1">
        <h3 className="font-semibold text-sm flex items-center gap-2 text-slate-700">
          <CalendarDays className="w-4 h-4 text-slate-500" />
          Activity Grid
        </h3>
        <span className="text-xs font-medium text-slate-500 bg-white px-2 py-1 rounded-md border border-slate-200 shadow-sm">
          Past {WEEKS} weeks
        </span>
      </div>

      <div className="overflow-x-auto pb-2 -mx-2 px-2 scrollbar-thin scrollbar-thumb-slate-300 scrollbar-track-transparent hover:scrollbar-thumb-slate-400 bg-white rounded-xl border border-slate-100 p-2 shadow-inner">
        <div className="flex gap-1" style={{ minWidth: "max-content" }}>
          {gridColumns.map((col, colIndex) => (
            <div key={colIndex} className="flex flex-col gap-1">
              {col.map((day, dayIndex) => (
                <div
                  key={dayIndex}
                  title={`${day.count} contributions on ${day.date.toDateString()}`}
                  className="w-[14px] h-[14px] rounded-[3px] transition-all hover:ring-2 ring-indigo-400 border border-black/5"
                  style={{ backgroundColor: getContributionColor(day.count) }}
                />
              ))}
            </div>
          ))}
        </div>
      </div>

      <div className="flex items-center justify-between mt-2 text-xs font-medium text-slate-500">
        <div className="flex gap-3 items-center ml-auto bg-white px-3 py-1.5 rounded-lg border border-slate-200 shadow-sm">
          <span>Less</span>
          <div className="flex gap-1 items-center">
            {[0, 1, 2, 3, 4].map((level) => (
              <div
                key={level}
                className="w-[12px] h-[12px] rounded-[3px] border border-black/5"
                style={{ backgroundColor: getContributionColor(level) }}
              />
            ))}
          </div>
          <span>More</span>
        </div>
      </div>
    </div>
  );
}
