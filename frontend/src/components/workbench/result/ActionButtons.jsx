import Link from 'next/link'

export default function ActionButtons() {
  return (
    <div className="flex flex-col gap-2">
      {/* Practice Again */}
      <button
        className="w-full flex items-center gap-3 px-5 py-3.5 rounded-xl text-sm font-semibold transition-all hover:opacity-80"
        style={{ background: '#ffffff', color: '#282f3f', border: '1px solid rgba(166,173,193,0.20)', boxShadow: '0 1px 6px 0 rgba(74,64,224,0.04)' }}
      >
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#4a40e0" strokeWidth="2">
          <path d="M1 4v6h6M23 20v-6h-6" />
          <path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15" />
        </svg>
        Practice Again
      </button>

      {/* Try Another Sentence */}
      <Link href="/workbench">
        <button
          className="w-full flex items-center gap-3 px-5 py-3.5 rounded-xl text-sm font-semibold transition-all hover:opacity-80"
          style={{ background: '#ffffff', color: '#282f3f', border: '1px solid rgba(166,173,193,0.20)', boxShadow: '0 1px 6px 0 rgba(74,64,224,0.04)' }}
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#4a40e0" strokeWidth="2">
            <path d="M9 18l6-6-6-6" />
          </svg>
          Try Another Sentence
        </button>
      </Link>

      {/* Go to Daily Tasks — primary */}
      <Link href="/dashboard">
        <button
          className="w-full flex items-center justify-center gap-2 py-3.5 rounded-xl text-sm font-bold text-white transition-all hover:opacity-90 active:scale-95"
          style={{ background: '#4a40e0', boxShadow: '0 4px 16px 0 rgba(74,64,224,0.25)' }}
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="white">
            <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z" />
          </svg>
          Go to Daily Tasks
        </button>
      </Link>
    </div>
  )
}