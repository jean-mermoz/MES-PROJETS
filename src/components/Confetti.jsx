import { useEffect, useRef } from 'react';

const COLORS = ['#D4AF6A', '#C68A2E', '#1F3E6B', '#ffffff', '#2a5298', '#C68A2E', '#D4AF6A'];

export default function Confetti({ active }) {
  const ref = useRef(null);

  useEffect(() => {
    if (!active || !ref.current) return;
    const canvas = ref.current;
    const ctx    = canvas.getContext('2d');
    canvas.width  = window.innerWidth;
    canvas.height = window.innerHeight;

    const pieces = Array.from({ length: 180 }, (_, i) => ({
      x:   Math.random() * canvas.width,
      y:  -20 - Math.random() * 300,
      w:   Math.random() * 10 + 4,
      h:   Math.random() * 5  + 2,
      vx:  (Math.random() - 0.5) * 3,
      vy:  Math.random() * 3 + 2,
      rot: Math.random() * 360,
      vr:  (Math.random() - 0.5) * 9,
      c:   COLORS[i % COLORS.length],
    }));

    const start = Date.now();
    let raf;

    const draw = () => {
      const elapsed = Date.now() - start;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const fade = elapsed > 2600 ? Math.max(0, 1 - (elapsed - 2600) / 900) : 1;

      pieces.forEach(p => {
        p.x  += p.vx;
        p.y  += p.vy;
        p.vy += 0.07;
        p.rot += p.vr;
        ctx.save();
        ctx.globalAlpha = fade;
        ctx.translate(p.x, p.y);
        ctx.rotate((p.rot * Math.PI) / 180);
        ctx.fillStyle = p.c;
        ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        ctx.restore();
      });

      if (elapsed < 3500) {
        raf = requestAnimationFrame(draw);
      } else {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }
    };

    raf = requestAnimationFrame(draw);
    return () => {
      cancelAnimationFrame(raf);
      if (ref.current) ref.current.getContext('2d')?.clearRect(0, 0, canvas.width, canvas.height);
    };
  }, [active]);

  return (
    <canvas
      ref={ref}
      style={{
        position: 'fixed', inset: 0,
        width: '100%', height: '100%',
        pointerEvents: 'none',
        zIndex: 99999,
        display: active ? 'block' : 'none',
      }}
    />
  );
}
