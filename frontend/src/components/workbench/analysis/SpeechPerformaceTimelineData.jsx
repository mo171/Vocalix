"use client";

import { useMemo } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceArea,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

function formatSeconds(ms) {
  return `${(ms / 1000).toFixed(1)}s`;
}

export default function SpeechPerformaceTimelineData({
  wordScores = [],
  timeAlignments = [],
}) {
  const timelineData = useMemo(() => {
    const alignments = Array.isArray(timeAlignments) && timeAlignments.length
      ? timeAlignments
      : wordScores.map((word) => ({
          word: word.word,
          start_ms: word.start_ms,
          end_ms: word.end_ms,
        }));

    return alignments.map((alignment, index) => {
      const matchingWord = wordScores[index] || {};
      const accuracy = Number(matchingWord.score || 0);
      const cumulativeAccuracy = alignments
        .slice(0, index + 1)
        .reduce((sum, _, scoreIndex) => {
          const currentScore = Number(wordScores[scoreIndex]?.score || 0);
          return sum + currentScore;
        }, 0);

      return {
        label: alignment.word || `Word ${index + 1}`,
        time: formatSeconds(alignment.end_ms || alignment.start_ms || index * 400),
        accuracy,
        fluency: Number((cumulativeAccuracy / (index + 1)).toFixed(2)),
      };
    });
  }, [timeAlignments, wordScores]);

  const longestPause = useMemo(() => {
    if (!Array.isArray(timeAlignments) || timeAlignments.length < 2) return null;

    let bestGap = 0;
    let bestStart = null;
    let bestEnd = null;
    for (let index = 1; index < timeAlignments.length; index += 1) {
      const previous = timeAlignments[index - 1];
      const current = timeAlignments[index];
      const gap = (current.start_ms || 0) - (previous.end_ms || 0);
      if (gap > bestGap) {
        bestGap = gap;
        bestStart = previous.end_ms || 0;
        bestEnd = current.start_ms || 0;
      }
    }

    if (bestGap < 600) return null;
    return {
      gapMs: bestGap,
      startLabel: formatSeconds(bestStart),
      endLabel: formatSeconds(bestEnd),
    };
  }, [timeAlignments]);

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
        {timelineData.length ? (
          <>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={timelineData}
                margin={{ top: 20, right: 10, left: -20, bottom: 0 }}
              >
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="time" tick={{ fontSize: 11, fill: "#64748b" }} />
                <YAxis hide domain={[0, 100]} />
                <Tooltip
                  contentStyle={{
                    borderRadius: "12px",
                    border: "none",
                    boxShadow:
                      "0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)",
                    padding: "12px",
                  }}
                  formatter={(value, name) => [`${Number(value).toFixed(1)}`, name]}
                  labelFormatter={(_, payload) => {
                    const point = payload?.[0]?.payload;
                    return point ? `${point.label} | ${point.time}` : "";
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

                {longestPause ? (
                  <ReferenceArea
                    x1={longestPause.startLabel}
                    x2={longestPause.endLabel}
                    fill="#fecdd3"
                    fillOpacity={0.35}
                  />
                ) : null}

                <Line
                  type="monotone"
                  dataKey="fluency"
                  name="Fluency"
                  stroke="#4a40e0"
                  strokeWidth={3}
                  dot={false}
                  activeDot={{ r: 6, fill: "#4a40e0", stroke: "#fff", strokeWidth: 2 }}
                />
                <Line
                  type="monotone"
                  dataKey="accuracy"
                  name="Accuracy"
                  stroke="#8b5cf6"
                  strokeWidth={2}
                  strokeDasharray="6 6"
                  dot={false}
                  activeDot={{ r: 6, fill: "#8b5cf6", stroke: "#fff", strokeWidth: 2 }}
                />
              </LineChart>
            </ResponsiveContainer>

            {longestPause ? (
              <div className="absolute top-[18%] left-[28%] -translate-x-1/2 -translate-y-1/2 z-10 pointer-events-none">
                <div className="bg-[#b91c1c] text-white text-[10px] font-bold px-3 py-1.5 rounded-lg shadow-md whitespace-nowrap">
                  Pause Detected ({(longestPause.gapMs / 1000).toFixed(1)}s)
                </div>
              </div>
            ) : null}
          </>
        ) : (
          <div className="flex h-full items-center justify-center text-sm text-slate-500">
            Timeline data will appear after the alignment step completes.
          </div>
        )}
      </div>
    </div>
  );
}
