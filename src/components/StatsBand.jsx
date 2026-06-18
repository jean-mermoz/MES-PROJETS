import { useState, useEffect, useRef } from 'react';
import { useSiteContent } from '../context/SiteContentContext';

function CountUp({ target, suffix, decimals, active }) {
  const [val, setVal] = useState(0);
  useEffect(() => {
    if (!active) return;
    const duration = 2200;
    const start = performance.now();
    const tick = (now) => {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      setVal(+(eased * target).toFixed(decimals));
      if (p < 1) requestAnimationFrame(tick);
      else setVal(target);
    };
    requestAnimationFrame(tick);
  }, [active, target, decimals]);
  return <>{val.toFixed(decimals)}{suffix}</>;
}

export default function StatsBand() {
  const { stats } = useSiteContent();
  const [active, setActive] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    const obs = new IntersectionObserver(
      ([e]) => { if (e.isIntersecting) { setActive(true); obs.disconnect(); } },
      { threshold: 0.3 }
    );
    if (ref.current) obs.observe(ref.current);
    return () => obs.disconnect();
  }, []);

  const go = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
  const items = stats?.items || [];

  return (
    <div className="stats-band" ref={ref}>
      <span className="section-label label-gold" style={{ opacity: .8 }}>
        {stats?.sectionLabel || 'Notre Histoire'}
      </span>
      <h2>{stats?.title || 'Une Villa qui porte son nom'}</h2>
      <p>{stats?.subtitle}</p>
      <div className="stats-row">
        {items.map((s, i) => (
          <div className={`stat reveal reveal-d${i + 1}`} key={i}>
            <span className="stat-num">
              <CountUp
                target={Number(s.target) || 0}
                suffix={s.suffix || ''}
                decimals={Number(s.decimals) || 0}
                active={active}
              />
            </span>
            <span className="stat-label">{s.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
