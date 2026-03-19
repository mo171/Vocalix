export default function PhrasesSection({ phrases }) {
  return (
    <div className="flex flex-col gap-4">
      <h2
        className="font-display font-bold text-lg"
        style={{ color: '#282f3f', letterSpacing: '-0.01em' }}
      >
        Phrases to Practice This Week
      </h2>

      <div className="flex flex-col gap-2.5">
        {phrases.map((phrase, i) => (
          <div
            key={i}
            className="flex items-center gap-3 rounded-xl px-4 py-3.5 transition-transform duration-200 hover:-translate-y-px hover:shadow-[0_8px_18px_rgba(74,64,224,0.08)]"
            style={{
              background: '#f8f9ff',
              border: '1px solid rgba(166,173,193,0.18)',
            }}
          >
            {/* Clock icon */}
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#a6adc1"
              strokeWidth="1.8"
                className="shrink-0"
            >
              <circle cx="12" cy="12" r="10" />
              <polyline points="12 6 12 12 16 14" />
            </svg>
            <p
              className="text-sm italic"
              style={{ color: '#545b6d' }}
            >
              {phrase}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}