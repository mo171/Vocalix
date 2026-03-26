import { useEffect, useState, useRef } from 'react';

// Returns [ref, progress] where progress is 0-1 for visible percent of the element
export function usePathLineProgress() {
  const ref = useRef(null);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    function onScroll() {
      if (!ref.current) return;
      const rect = ref.current.getBoundingClientRect();
      const windowHeight = window.innerHeight;
      const total = rect.height;
      if (total === 0) return setProgress(0);
      // Calculate how much of the section is visible in the viewport
      const visible = Math.min(windowHeight, rect.bottom) - Math.max(0, rect.top);
      const pct = Math.max(0, Math.min(1, visible / total));
      setProgress(pct);
    }
    window.addEventListener('scroll', onScroll);
    window.addEventListener('resize', onScroll);
    onScroll();
    return () => {
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
    };
  }, []);

  return [ref, progress];
}
