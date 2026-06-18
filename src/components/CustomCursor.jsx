import { useState, useEffect, useRef } from 'react';

export default function CustomCursor() {
  const dotRef  = useRef(null);
  const ringRef = useRef(null);
  const target  = useRef({ x: -200, y: -200 });
  const ring    = useRef({ x: -200, y: -200 });
  const [hover,    setHover]    = useState(false);
  const [clicking, setClicking] = useState(false);

  useEffect(() => {
    let raf;

    const onMove = (e) => {
      target.current = { x: e.clientX, y: e.clientY };
      if (dotRef.current) {
        dotRef.current.style.left = e.clientX + 'px';
        dotRef.current.style.top  = e.clientY + 'px';
      }
      const el = e.target.closest('button, a, input, select, textarea, label, [role="button"]');
      setHover(!!el);
    };

    const animateRing = () => {
      ring.current.x += (target.current.x - ring.current.x) * 0.16;
      ring.current.y += (target.current.y - ring.current.y) * 0.16;
      if (ringRef.current) {
        ringRef.current.style.left = ring.current.x + 'px';
        ringRef.current.style.top  = ring.current.y + 'px';
      }
      raf = requestAnimationFrame(animateRing);
    };

    raf = requestAnimationFrame(animateRing);
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mousedown', () => setClicking(true));
    window.addEventListener('mouseup',   () => setClicking(false));

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener('mousemove', onMove);
    };
  }, []);

  return (
    <>
      <div ref={dotRef}
        className={`cursor-dot${clicking ? ' cursor-click' : ''}`}
      />
      <div ref={ringRef}
        className={`cursor-ring${hover ? ' cursor-hover' : ''}${clicking ? ' cursor-click' : ''}`}
      />
    </>
  );
}
