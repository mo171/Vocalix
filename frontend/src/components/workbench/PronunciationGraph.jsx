"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { TrendingUp } from "lucide-react";

const pronunciationData = [
  { date: "Mon", score: 65 },
  { date: "Tue", score: 70 },
  { date: "Wed", score: 68 },
  { date: "Thu", score: 75 },
  { date: "Fri", score: 82 },
  { date: "Sat", score: 80 },
  { date: "Sun", score: 85 },
];

export default function PronunciationGraph() {
  return (
    <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-[0_2px_12px_rgba(74,64,224,0.04)] flex flex-col gap-4 transition-shadow hover:shadow-md">
      <div className="flex justify-between items-center">
        <h3 className="font-semibold text-sm flex items-center gap-2 text-slate-600">
          <TrendingUp className="w-4 h-4 text-indigo-600" />
          Pronunciation Score
        </h3>
        <span className="text-xs font-bold text-emerald-600 bg-emerald-50 px-2 py-1 rounded-md">
          +5% week
        </span>
      </div>
      <div className="h-[180px] w-full mt-2">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={pronunciationData}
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
              domain={["dataMin - 5", "dataMax + 5"]}
            />
            <Tooltip
              contentStyle={{
                borderRadius: "8px",
                border: "none",
                boxShadow: "0 4px 20px rgba(0,0,0,0.08)",
              }}
              itemStyle={{ color: "#4f46e5", fontWeight: "bold" }}
            />
            <Line
              type="monotone"
              dataKey="score"
              stroke="#4f46e5"
              strokeWidth={3}
              dot={{ r: 4, fill: "#4f46e5", strokeWidth: 2, stroke: "#fff" }}
              activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
