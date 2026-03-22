export default function SessionControls({ micOn, camOn, onToggleMic, onToggleCam, onEnd }) {
  const controls = [
    {
      id: 'mic',
      active: micOn,
      onClick: onToggleMic,
      activeIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.91-3c-.49 0-.9.36-.98.85C16.52 14.2 14.47 16 12 16s-4.52-1.8-4.93-4.15c-.08-.49-.49-.85-.98-.85-.61 0-1.09.54-1 1.14.49 3 2.89 5.35 5.91 5.78V20c0 .55.45 1 1 1s1-.45 1-1v-2.08c3.02-.43 5.42-2.78 5.91-5.78.1-.6-.39-1.14-1-1.14z" />
        </svg>
      ),
      inactiveIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M19 11h-1.7c0 .74-.16 1.43-.43 2.05l1.23 1.23c.56-.98.9-2.09.9-3.28zm-4.02.17c0-.06.02-.11.02-.17V5c0-1.66-1.34-3-3-3S9 3.34 9 5v.18l5.98 5.99zM4.27 3L3 4.27l6.01 6.01V11c0 1.66 1.33 3 2.99 3 .22 0 .44-.03.65-.08l1.66 1.66c-.71.33-1.5.52-2.31.52-2.76 0-5.3-2.1-5.3-5.1H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c.91-.13 1.77-.45 2.54-.9L19.73 21 21 19.73 4.27 3z" />
        </svg>
      ),
    },
    {
      id: 'cam',
      active: camOn,
      onClick: onToggleCam,
      activeIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M17 10.5V7c0-.55-.45-1-1-1H4c-.55 0-1 .45-1 1v10c0 .55.45 1 1 1h12c.55 0 1-.45 1-1v-3.5l4 4v-11l-4 4z" />
        </svg>
      ),
      inactiveIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M21 6.5l-4 4V7c0-.55-.45-1-1-1H9.82L21 17.18V6.5zM3.27 2L2 3.27 4.73 6H4c-.55 0-1 .45-1 1v10c0 .55.45 1 1 1h12c.21 0 .39-.08.54-.18L19.73 21 21 19.73 3.27 2z" />
        </svg>
      ),
    },
    {
      id: 'screen',
      active: true,
      onClick: () => {},
      activeIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M20 3h-16c-1.1 0-2 .9-2 2v11c0 1.1.9 2 2 2h5l-2 3v1h10v-1l-2-3h5c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 13h-16V5h16v11z" />
        </svg>
      ),
      inactiveIcon: null,
    },
    {
      id: 'emoji',
      active: true,
      onClick: () => {},
      activeIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm3.5-9c.83 0 1.5-.67 1.5-1.5S16.33 8 15.5 8 14 8.67 14 9.5s.67 1.5 1.5 1.5zm-7 0c.83 0 1.5-.67 1.5-1.5S9.33 8 8.5 8 7 8.67 7 9.5 7.67 11 8.5 11zm3.5 6.5c2.33 0 4.31-1.46 5.11-3.5H6.89c.8 2.04 2.78 3.5 5.11 3.5z" />
        </svg>
      ),
      inactiveIcon: null,
    },
    {
      id: 'more',
      active: true,
      onClick: () => {},
      activeIcon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
          <path d="M12 8c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zm0 2c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm0 6c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z" />
        </svg>
      ),
      inactiveIcon: null,
    },
  ]

  return (
    <div
      className="flex shrink-0 flex-wrap items-center justify-center gap-2.5 py-3 sm:gap-3 sm:py-4"
      style={{ borderTop: '1px solid rgba(255,255,255,0.05)' }}
    >
      {controls.map((c) => (
        <button
          key={c.id}
          type="button"
          onClick={c.onClick}
          className="flex h-10 w-10 items-center justify-center rounded-full transition-all hover:opacity-80 active:scale-95 sm:h-11 sm:w-11"
          style={{
            background: c.active ? 'rgba(255,255,255,0.12)' : 'rgba(239,68,68,0.25)',
          }}
        >
          {c.active ? c.activeIcon : (c.inactiveIcon || c.activeIcon)}
        </button>
      ))}

      {/* End call — separate, red */}
      <button
        type="button"
        onClick={() => onEnd?.()}
        className="flex h-10 w-10 items-center justify-center rounded-full transition-all hover:opacity-90 active:scale-95 sm:h-11 sm:w-11"
        style={{ background: '#ef4444', boxShadow: '0 4px 16px 0 rgba(239,68,68,0.40)' }}
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="white">
          <path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z" transform="rotate(135, 12, 12)" />
        </svg>
      </button>
    </div>
  )
}