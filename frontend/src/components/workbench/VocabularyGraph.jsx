"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Activity } from "lucide-react";

const vocabularyData = [
  { date: "Mon", words: 12 },
  { date: "Tue", words: 15 },
  { date: "Wed", words: 10 },
  { date: "Thu", words: 22 },
  { date: "Fri", words: 18 },
  { date: "Sat", words: 25 },
  { date: "Sun", words: 30 },
];

export default function VocabularyGraph() {
  return (
    <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-[0_2px_12px_rgba(74,64,224,0.04)] flex flex-col gap-4 transition-shadow hover:shadow-md">
      <div className="flex justify-between items-center">
        <h3 className="font-semibold text-sm flex items-center gap-2 text-slate-600">
          <Activity className="w-4 h-4 text-emerald-500" />
          Words Learned
        </h3>
        <span className="text-xs font-bold text-indigo-600 bg-indigo-50 px-2 py-1 rounded-md">
          132 total
        </span>
      </div>
      <div className="h-[180px] w-full mt-2">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={vocabularyData}
            margin={{ top: 5, right: 5, left: -25, bottom: 0 }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
              stroke="#f1f5f9"
            />
            <XAxis
              dataKey="date"
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 11, fill: "#94a3b8" }}
              dy={10}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 11, fill: "#94a3b8" }}
            />
            <Tooltip
              cursor={{ fill: "#f8fafc" }}
              contentStyle={{
                borderRadius: "8px",
                border: "none",
                boxShadow: "0 4px 20px rgba(0,0,0,0.08)",
              }}
              itemStyle={{ color: "#10b981", fontWeight: "bold" }}
            />
            <Bar
              dataKey="words"
              fill="#10b981"
              radius={[4, 4, 0, 0]}
              barSize={16}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
