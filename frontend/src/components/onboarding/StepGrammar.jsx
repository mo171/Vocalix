'use client'

const questions = [
  {
    id: 'q1',
    label: 'QUESTION 1',
    labelColor: '#4a40e0',
    labelBg: '#e8e7ff',
    question: 'She ____ to the market yesterday.',
    options: ['goes', 'went', 'going', 'gone'],
    correct: 'went',
  },
  {
    id: 'q2',
    label: 'QUESTION 2',
    labelColor: '#983772',
    labelBg: '#fde8f4',
    question: 'If I ____ more time, I would learn French.',
    options: ['have', 'had', 'having', 'has'],
    correct: 'had',
  },
  {
    id: 'q3',
    label: 'QUESTION 3',
    labelColor: '#4a40e0',
    labelBg: '#e8e7ff',
    question: 'She ____ been working here for five years.',
    options: ['have', 'has', 'had', 'having'],
    correct: 'has',
  },
]

export default function StepGrammar({ answers, onAnswer }) {
  return (
    <div className="flex flex-col gap-5 md:gap-6">
      <div className="space-y-2">
        <h1 className="font-display font-extrabold text-3xl md:text-4xl" style={{ color: '#282f3f', letterSpacing: '-0.02em' }}>
          Test your grammar skills
        </h1>
        <p className="text-sm leading-relaxed md:text-base" style={{ color: '#545b6d' }}>
          Answer a few quick questions to help our AI understand your current grasp of English structure.
        </p>
      </div>

      <div className="flex flex-col gap-5">
        {questions.map((q) => (
          <div
            key={q.id}
            className="rounded-2xl p-5 md:p-7"
            style={{ background: '#ffffff', boxShadow: '0 2px 16px 0 rgba(74,64,224,0.06)' }}
          >
            {/* Label badge */}
            <span
              className="inline-block text-[11px] font-bold uppercase tracking-widest px-3 py-1 rounded-full mb-4"
              style={{ background: q.labelBg, color: q.labelColor }}
            >
              {q.label}
            </span>

            <p className="mb-4 text-[15px] font-semibold md:mb-5 md:text-base" style={{ color: '#282f3f' }}>
              {q.question}
            </p>

            {/* Options grid */}
            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 sm:gap-3">
              {q.options.map((opt) => {
                const selected = answers[q.id] === opt
                return (
                  <button
                    key={opt}
                    onClick={() => onAnswer(q.id, opt)}
                    className="flex items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-medium transition-all sm:px-5 sm:py-3.5"
                    style={{
                      background: selected ? '#4a40e0' : '#f5f6ff',
                      color: selected ? '#ffffff' : '#282f3f',
                      border: selected ? '2px solid #4a40e0' : '2px solid transparent',
                    }}
                  >
                    {/* Radio dot */}
                    <span
                      className="w-5 h-5 rounded-full flex-shrink-0 flex items-center justify-center border-2 transition-all"
                      style={{
                        borderColor: selected ? 'white' : '#a6adc1',
                        background: selected ? 'white' : 'transparent',
                      }}
                    >
                      {selected && (
                        <span className="w-2.5 h-2.5 rounded-full" style={{ background: '#4a40e0' }} />
                      )}
                    </span>
                    {opt}
                  </button>
                )
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}