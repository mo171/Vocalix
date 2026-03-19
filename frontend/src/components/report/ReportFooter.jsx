export default function ReportFooter() {
  return (
    <div
      className="flex items-center justify-between px-10 py-5 mt-2"
      style={{ borderTop: '1px solid rgba(166,173,193,0.15)' }}
    >
      {/* Verified badge */}
      <div className="flex items-center gap-3">
        {/* Mini avatar */}
        <div
          className="flex h-9 w-9 items-center justify-center rounded-full transition-transform duration-200 hover:scale-105"
          style={{ background: 'linear-gradient(135deg, #d9e2fd, #c7c4f8)' }}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="#4a40e0">
            <path d="M12 12c2.21 0 4-1.79 4-4S14.21 4 12 4 8 5.79 8 8s1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
          </svg>
        </div>
        <div>
          <p className="text-xs font-semibold" style={{ color: '#282f3f' }}>
            Verified by AI Tutor
          </p>
          <p className="text-[10px]" style={{ color: '#a6adc1' }}>
            Vocalyx Digital v2.4
          </p>
        </div>
      </div>

      {/* Share + Download */}
      <div className="flex items-center gap-3">
        <button
          className="flex h-8 w-8 items-center justify-center rounded-lg transition-all duration-200 hover:-translate-y-px hover:bg-surface-low"
          style={{ color: '#545b6d' }}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
            <path d="M18 16c-.79 0-1.5.31-2.03.81L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.06-4.11c.53.5 1.24.81 2.03.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.03 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.03-.81l7.06 4.11c-.05.23-.09.46-.09.7 0 1.66 1.34 3 3 3s3-1.34 3-3-1.34-3-3-3z" />
          </svg>
        </button>
        <button
          className="flex h-8 w-8 items-center justify-center rounded-lg transition-all duration-200 hover:-translate-y-px hover:bg-surface-low"
          style={{ color: '#545b6d' }}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
            <path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z" />
          </svg>
        </button>
      </div>
    </div>
  )
}