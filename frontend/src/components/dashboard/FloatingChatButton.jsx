import Link from 'next/link'

export default function FloatingChatButton() {
  return (
    <Link href="/chat/session/new">
      <button
        className="fixed bottom-6 right-6 z-50 hidden h-12 w-12 items-center justify-center rounded-full shadow-xl transition-all hover:scale-110 active:scale-95 md:flex"
        style={{
          background: 'linear-gradient(135deg, #4a40e0, #6448b2)',
          boxShadow: '0 8px 24px 0 rgba(74,64,224,0.35)',
        }}
        aria-label="Open chat"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="white">
          <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
        </svg>
      </button>
    </Link>
  )
}