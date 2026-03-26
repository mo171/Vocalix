"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  ReferenceArea,
  Tooltip,
} from "recharts";

const timelineData = [
  { time: "0s", fluency: 40, accuracy: 30 },
  { time: "2s", fluency: 42, accuracy: 35 },
  { time: "4s", fluency: 45, accuracy: 40 },
  { time: "6s", fluency: 65, accuracy: 50 },
  { time: "8s", fluency: 80, accuracy: 70 },
  { time: "10s", fluency: 90, accuracy: 85 },
  { time: "12s", fluency: 85, accuracy: 90 },
  { time: "14s", fluency: 60, accuracy: 75 },
  { time: "16s", fluency: 40, accuracy: 50 },
  { time: "18s", fluency: 30, accuracy: 40 },
  { time: "20s", fluency: 60, accuracy: 70 },
  { time: "22s", fluency: 80, accuracy: 90 },
];

export default function SpeechPerformaceTimline() {
  return (
    <div className="bg-[#f8f9fe] rounded-3xl p-6 shadow-inner w-full border border-slate-100 mt-6 relative">
      <div className="flex justify-between items-center mb-6">
        <h3 className="text-[12px] font-bold tracking-[0.1em] text-[#6b7280] uppercase">
          Speech Performance Timeline
        </h3>
        <div className="flex items-center gap-4 text-[12px] font-semibold text-[#64748b]">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#4a40e0]" />
            Fluency
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#8b5cf6]" />
            Accuracy
          </div>
        </div>
      </div>

      <div className="h-[240px] w-full relative">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={timelineData}
            margin={{ top: 20, right: 10, left: -20, bottom: 0 }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
              stroke="#e2e8f0"
            />
            <XAxis dataKey="time" hide />
            <YAxis hide domain={["dataMin - 10", "dataMax + 10"]} />

            <Tooltip
              contentStyle={{
                borderRadius: "12px",
                border: "none",
                boxShadow:
                  "0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)",
                padding: "12px",
              }}
              itemStyle={{ fontWeight: "bold" }}
              labelStyle={{
                color: "#64748b",
                marginBottom: "4px",
                fontSize: "12px",
              }}
              cursor={{
                stroke: "#cbd5e1",
                strokeWidth: 1,
                strokeDasharray: "4 4",
              }}
            />

            {/* Render Pause Area */}
            <ReferenceArea x1="4s" x2="6s" fill="#fecdd3" fillOpacity={0.4} />

            {/* Simulated Fluency line (Solid Blue) */}
            <Line
              type="monotone"
              dataKey="fluency"
              name="Fluency"
              stroke="#4a40e0"
              strokeWidth={3}
              dot={false}
              activeDot={{
                r: 6,
                fill: "#4a40e0",
                stroke: "#fff",
                strokeWidth: 2,
              }}
            />
            {/* Simulated Accuracy line (Dashed Purple) */}
            <Line
              type="monotone"
              dataKey="accuracy"
              name="Accuracy"
              stroke="#8b5cf6"
              strokeWidth={2}
              strokeDasharray="6 6"
              dot={false}
              activeDot={{
                r: 6,
                fill: "#8b5cf6",
                stroke: "#fff",
                strokeWidth: 2,
              }}
            />
          </LineChart>
        </ResponsiveContainer>

        {/* Custom Pause Label mimicking the image */}
        <div className="absolute top-[30%] left-[25%] -translate-x-1/2 -translate-y-1/2 z-10 pointer-events-none">
          <div className="bg-[#b91c1c] text-white text-[10px] font-bold px-3 py-1.5 rounded-lg shadow-md whitespace-nowrap animate-pulse">
            Pause Detected (1.2s)
          </div>
        </div>
      </div>
    </div>
  );
}
