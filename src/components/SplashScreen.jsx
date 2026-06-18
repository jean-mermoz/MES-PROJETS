import { useEffect, useState } from 'react';

const PARTICLES = Array.from({ length: 14 }, (_, i) => ({
  left:     5 + (i * 6.8)  % 90,
  delay:    (i * 0.22) % 2.2,
  size:     3 + (i * 1.9)  % 5,
  duration: 2.4 + (i * 0.35) % 2,
}));

export default function SplashScreen({ onDone }) {
  const [hiding, setHiding] = useState(false);

  useEffect(() => {
    const t1 = setTimeout(() => setHiding(true), 2400);
    const t2 = setTimeout(onDone, 3050);
    return () => { clearTimeout(t1); clearTimeout(t2); };
  }, [onDone]);

  return (
    <div className={`splash${hiding ? ' splash-hide' : ''}`}>
      {PARTICLES.map((p, i) => (
        <div
          key={i}
          className="splash-particle"
          style={{
            left:              `${p.left}%`,
            width:             p.size,
            height:            p.size,
            animationDelay:    `${p.delay}s`,
            animationDuration: `${p.duration}s`,
          }}
        />
      ))}
      <div className="splash-content">
        <div className="splash-logo-wrap">
          <div className="splash-line" />
          <div className="splash-logo">VILLA LTJ</div>
          <div className="splash-line" />
        </div>
        <p className="splash-sub">Gastronomie Ivoiro-Camerounaise</p>
        <p className="splash-tagline">Restaurant &amp; Hôtel · Abidjan</p>
        <div className="splash-loader">
          <div className="splash-loader-bar" />
        </div>
      </div>
    </div>
  );
}
