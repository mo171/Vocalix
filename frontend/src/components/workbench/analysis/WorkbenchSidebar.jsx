"use client";

import { Gauge, Lightbulb } from "lucide-react";
import { PieChart, Pie, Cell, ResponsiveContainer } from "recharts";

function describeScore(score) {
  if (score >= 85) return "Excellent clarity across the full sentence.";
  if (score >= 70) return "Strong attempt with a few words to tighten up.";
  if (score >= 50) return "Good base. Focus on problem words and record again.";
  return "Early draft. Another take should produce a better score.";
}

function OverallCard({ overallScore }) {
  const score = Math.round(Number(overallScore || 0));
  const data = [
    { name: "Completed", value: score },
    { name: "Remaining", value: Math.max(0, 100 - score) },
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
              <linearGradient id="workbenchProgressGradient" x1="0" y1="0" x2="0" y2="1">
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
              <Cell fill="url(#workbenchProgressGradient)" />
              <Cell fill="#ffffff" />
            </Pie>
          </PieChart>
        </ResponsiveContainer>

        <div className="absolute inset-0 flex flex-col items-center justify-center pt-1">
          <span
            className="text-[46px] font-extrabold text-[#1f2937] leading-none tracking-tighter"
            style={{ fontFamily: "Inter, sans-serif" }}
          >
            {score}
          </span>
          <span className="text-[12px] text-[#64748b] font-bold mt-1">/ 100</span>
        </div>
      </div>

      <div className="mt-8 text-center">
        <h4 className="text-[18px] font-bold text-[#1e293b] mb-1">Overall Fluency</h4>
        <p className="text-[13px] text-[#64748b] leading-relaxed">
          {describeScore(score)}
        </p>
      </div>
    </div>
  );
}

function InsightsCard({ weakWords, onPracticeAgain, onTryAnotherSentence }) {
  const highlightedWords = weakWords.slice(0, 3);
  const averageWeakScore = highlightedWords.length
    ? Math.round(
        highlightedWords.reduce((sum, word) => sum + Number(word.score || 0), 0) /
          highlightedWords.length
      )
    : null;

  return (
    <div className="w-full mt-6">
      <h3 className="text-[12px] font-bold tracking-[0.1em] text-[#6b7280] uppercase mb-4">
        Personalized Insights
      </h3>

      <div className="flex flex-col gap-4">
        {highlightedWords.length ? (
          highlightedWords.map((word, index) => (
            <div
              key={`${word.word}-${index}`}
              className="bg-white rounded-2xl p-5 border-l-4 border-[#9d174d] shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1"
            >
              <div className="flex items-center gap-3 mb-2">
                <div className="w-8 h-8 rounded-full bg-[#fdf2f8] flex items-center justify-center text-[#9d174d]">
                  <Lightbulb size={16} strokeWidth={2.5} />
                </div>
                <h4 className="text-[14px] font-bold text-[#1e293b]">{`Practice "${word.word}"`}</h4>
              </div>
              <p className="text-[13px] text-[#64748b] leading-relaxed mb-3">
                {word.tip || `This word scored ${Math.round(Number(word.score || 0))}/100. One more focused repetition should help.`}
              </p>
              {word.phonemes ? (
                <p className="text-[12px] font-semibold text-[#4f46e5]">
                  Focus phonemes: {word.phonemes}
                </p>
              ) : null}
            </div>
          ))
        ) : (
          <div className="bg-white rounded-2xl p-5 border-l-4 border-[#10b981] shadow-sm">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-8 h-8 rounded-full bg-[#ecfdf5] flex items-center justify-center text-[#10b981]">
                <Lightbulb size={16} strokeWidth={2.5} />
              </div>
              <h4 className="text-[14px] font-bold text-[#1e293b]">
                Clean word-by-word delivery
              </h4>
            </div>
            <p className="text-[13px] text-[#64748b] leading-relaxed">
              Nice work. This recording did not produce any incorrect or partial words.
            </p>
          </div>
        )}

        <div className="bg-white rounded-2xl p-5 border-l-4 border-[#3b82f6] shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-8 h-8 rounded-full bg-[#eff6ff] flex items-center justify-center text-[#3b82f6]">
              <Gauge size={16} strokeWidth={2.5} />
            </div>
            <h4 className="text-[14px] font-bold text-[#1e293b]">Review Snapshot</h4>
          </div>
          <p className="text-[13px] text-[#64748b] leading-relaxed">
            {averageWeakScore !== null
              ? `Your average score across the focus words is ${averageWeakScore}/100. Tighten those words first, then record again.`
              : "All scored words cleared the correct threshold. Try a harder sentence next."}
          </p>
        </div>

        <div className="mt-4 flex flex-col gap-3">
          <button
            onClick={onPracticeAgain}
            className="w-full bg-[#4f46e5] hover:bg-[#4338ca] text-white py-3.5 rounded-xl font-bold transition-all shadow-md shadow-indigo-200 active:scale-95 text-[14px]"
          >
            Practice Again
          </button>

          <button
            onClick={onTryAnotherSentence}
            className="w-full bg-white hover:bg-slate-50 text-[#1e293b] border border-slate-200 py-3.5 rounded-xl font-bold transition-all active:scale-95 text-[14px] shadow-sm"
          >
            Try Another Sentence
          </button>

          <button
            onClick={onTryAnotherSentence}
            className="w-full text-[#4f46e5] hover:text-[#4338ca] font-bold py-2 mt-1 transition-colors text-[14px]"
          >
            Go to Daily Tasks
          </button>
        </div>
      </div>
    </div>
  );
}

export default function WorkbenchSidebar({
  overallScore,
  weakWords = [],
  onPracticeAgain,
  onTryAnotherSentence,
}) {
  return (
    <aside className="w-[320px] flex flex-col shrink-0">
      <OverallCard overallScore={overallScore} />
      <InsightsCard
        weakWords={weakWords}
        onPracticeAgain={onPracticeAgain}
        onTryAnotherSentence={onTryAnotherSentence}
      />
    </aside>
  );
}
