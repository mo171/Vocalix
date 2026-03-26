"use client";

import { PieChart, Pie, Cell, ResponsiveContainer } from "recharts";

export default function OverallPerformance() {
  const score = 68;
  const data = [
    { name: "Completed", value: score },
    { name: "Remaining", value: 100 - score },
  ];

  return (
    <div className="bg-[#e4ebf5] rounded-3xl p-6 flex flex-col items-center justify-center relative overflow-hidden transition-all duration-300 hover:shadow-lg w-full">
      <h3 className="text-[12px] font-bold tracking-[0.1em] text-[#6b7280] uppercase mb-6 self-start">
        Overall Performance
      </h3>

      <div className="relative flex items-center justify-center transform transition-transform hover:scale-105 duration-500 w-[160px] h-[160px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <defs>
              <linearGradient id="progressGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#812759" />
                <stop offset="100%" stopColor="#4f46e5" />
              </linearGradient>
            </defs>
            <Pie
              data={data}
              innerRadius={60}
              outerRadius={74}
              startAngle={90}
              endAngle={-270}
              dataKey="value"
              stroke="none"
              cornerRadius={10}
            >
              <Cell fill="url(#progressGradient)" />
              <Cell fill="#ffffff" />
            </Pie>
          </PieChart>
        </ResponsiveContainer>

        {/* Score Text */}
        <div className="absolute inset-0 flex flex-col items-center justify-center pt-1">
          <span
            className="text-[46px] font-extrabold text-[#1f2937] leading-none tracking-tighter"
            style={{ fontFamily: "Inter, sans-serif" }}
          >
            {score}
          </span>
          <span className="text-[12px] text-[#64748b] font-bold mt-1">
            / 100
          </span>
        </div>
      </div>

      <div className="mt-8 text-center">
        <h4 className="text-[18px] font-bold text-[#1e293b] mb-1">
          Overall Fluency
        </h4>
        <p className="text-[13px] text-[#64748b] leading-relaxed">
          Solid performance, focus on consonant clarity.
        </p>
      </div>
    </div>
  );
}
