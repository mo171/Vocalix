export default function VocabularySection({ vocabulary }) {
  return (
    <div className="flex flex-col gap-4">
      <h2
        className="font-display font-bold text-lg"
        style={{ color: '#282f3f', letterSpacing: '-0.01em' }}
      >
        Vocabulary Improvement
      </h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {vocabulary.map((v, i) => (
          <div
            key={i}
            className="flex flex-col gap-3 rounded-xl p-5 transition-transform duration-200 hover:-translate-y-px hover:shadow-[0_10px_20px_rgba(74,64,224,0.08)]"
            style={{
              background: '#f8f9ff',
              border: '1px solid rgba(166,173,193,0.18)',
            }}
          >
            {/* Common usage */}
            <div>
              <p
                className="text-[10px] font-bold uppercase tracking-widest mb-1.5"
                style={{ color: '#a6adc1' }}
              >
                Common Usage
              </p>
              <p
                className="text-sm font-medium"
                style={{ color: '#545b6d' }}
              >
                {v.commonUsage}
              </p>
            </div>

            {/* Elevated alternatives */}
            <div>
              <p
                className="text-[10px] font-bold uppercase tracking-widest mb-2"
                style={{ color: '#a6adc1' }}
              >
                Elevated Alternatives
              </p>
              <div className="flex flex-wrap gap-2">
                {v.elevatedAlternatives.map((alt) => (
                  <span
                    key={alt}
                    className="rounded-full px-3 py-1 text-xs font-semibold transition-transform duration-200 hover:-translate-y-px"
                    style={{ background: '#e8e7ff', color: '#4a40e0' }}
                  >
                    {alt}
                  </span>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}