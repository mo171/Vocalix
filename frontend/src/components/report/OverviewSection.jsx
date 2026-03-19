export default function OverviewSection({ overview }) {
  return (
    <div className="flex flex-col gap-3">
      <h2
        className="font-display font-bold text-lg"
        style={{ color: '#282f3f', letterSpacing: '-0.01em' }}
      >
        Overview
      </h2>
      <p
        className="text-sm leading-relaxed"
        style={{ color: '#545b6d' }}
        dangerouslySetInnerHTML={{ __html: overview }}
      />
    </div>
  )
}