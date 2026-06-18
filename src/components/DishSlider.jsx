import { useState, useEffect, useCallback, useRef } from 'react';

const DESKTOP_OFFSETS = {
  '-2': { tx: -820, scale: 0.60, opacity: 0.55, z: 1 },
  '-1': { tx: -450, scale: 0.82, opacity: 0.85, z: 5 },
   '0': { tx:    0, scale: 1.00, opacity: 1.00, z: 10 },
   '1': { tx:  450, scale: 0.82, opacity: 0.85, z: 5 },
   '2': { tx:  820, scale: 0.60, opacity: 0.55, z: 1 },
};

const MOBILE_OFFSETS = {
  '-2': { tx: -300, scale: 0.48, opacity: 0.28, z: 1 },
  '-1': { tx: -148, scale: 0.82, opacity: 0.78, z: 5 },
   '0': { tx:    0, scale: 1.00, opacity: 1.00, z: 10 },
   '1': { tx:  148, scale: 0.82, opacity: 0.78, z: 5 },
   '2': { tx:  300, scale: 0.48, opacity: 0.28, z: 1 },
};

function cardStyle(i, current, total, offsets) {
  let off = i - current;
  if (off > total / 2) off -= total;
  if (off < -total / 2) off += total;
  if (Math.abs(off) > 2) return { visibility: 'hidden', pointerEvents: 'none' };
  const c = offsets[String(off)];
  return {
    transform: `translateX(calc(-50% + ${c.tx}px)) translateY(-50%) scale(${c.scale})`,
    opacity: c.opacity,
    zIndex: c.z,
    cursor: off !== 0 ? 'pointer' : 'default',
    transition: 'transform 0.5s cubic-bezier(0.25,0.46,0.45,0.94), opacity 0.5s ease',
  };
}

export default function DishSlider({ items, onAdd }) {
  const [current,  setCurrent]  = useState(0);
  const [tilt,     setTilt]     = useState({ x: 0, y: 0 });
  const [added,    setAdded]    = useState(false);
  const [isMobile, setIsMobile] = useState(window.innerWidth < 640);
  const tilting = useRef(false);

  useEffect(() => {
    const handle = () => setIsMobile(window.innerWidth < 640);
    window.addEventListener('resize', handle);
    return () => window.removeEventListener('resize', handle);
  }, []);

  const offsets = isMobile ? MOBILE_OFFSETS : DESKTOP_OFFSETS;

  const next = useCallback(() => { setCurrent(c => (c + 1) % items.length); setAdded(false); }, [items.length]);
  const prev = useCallback(() => { setCurrent(c => (c - 1 + items.length) % items.length); setAdded(false); }, [items.length]);

  const handleAdd = (e) => {
    e.stopPropagation();
    onAdd(items[current]);
    setAdded(true);
    setTimeout(() => setAdded(false), 1400);
  };

  useEffect(() => {
    const t = setTimeout(next, 2500);
    return () => clearTimeout(t);
  }, [current, next]);

  const handleMouseMove = useCallback((e) => {
    tilting.current = true;
    const rect = e.currentTarget.getBoundingClientRect();
    const rx = ((e.clientY - rect.top  - rect.height / 2) / (rect.height / 2)) * -10;
    const ry = ((e.clientX - rect.left - rect.width  / 2) / (rect.width  / 2)) *  10;
    setTilt({ x: rx, y: ry });
  }, []);

  const handleMouseLeave = useCallback(() => {
    tilting.current = false;
    setTilt({ x: 0, y: 0 });
  }, []);

  const handleCardClick = (i) => {
    let off = i - current;
    const total = items.length;
    if (off > total / 2) off -= total;
    if (off < -total / 2) off += total;
    if (off === 0) {
      onAdd(items[current]);
      setAdded(true);
      setTimeout(() => setAdded(false), 1400);
    } else if (off > 0) next();
    else prev();
  };

  const active = items[current];

  return (
    <div className="dcf-wrap">
      <div className="dcf-stage-clip">
        <div className="dcf-stage">
          {items.map((d, i) => {
            const isActive = i === current;
            const base = cardStyle(i, current, items.length, offsets);
            const style = isActive
              ? {
                  ...base,
                  transform: `translateX(-50%) translateY(-50%) scale(1) rotateX(${tilt.x}deg) rotateY(${tilt.y}deg)`,
                  transformStyle: 'preserve-3d',
                  transition: tilting.current
                    ? 'transform 0.07s ease, box-shadow 0.3s ease'
                    : 'transform 0.5s cubic-bezier(0.25,0.46,0.45,0.94), opacity 0.5s ease, box-shadow 0.3s ease',
                }
              : base;

            return (
              <div
                key={i}
                className={`dcf-card${isActive ? ' dcf-card-active' : ''}`}
                style={style}
                onMouseMove={isActive ? handleMouseMove : undefined}
                onMouseLeave={isActive ? handleMouseLeave : undefined}
                onClick={() => handleCardClick(i)}
              >
                <div className="dcf-card-img">
                  <img src={d.img} alt={d.name} />
                  {d.badge && <div className="dcf-badge">{d.badge}</div>}
                  {isActive && !added && (
                    <div className="dcf-click-hint">
                      <span className="dcf-hint-arrow">↑</span>
                      <span className="dcf-hint-label">Cliquer pour commander</span>
                    </div>
                  )}
                </div>
                <div className="dcf-card-body">
                  <div className="dcf-card-name">{d.name}</div>
                  <p className="dcf-card-desc">{d.desc}</p>
                  <div className="dcf-card-footer">
                    <div className="dcf-card-price">{d.price}</div>
                    {isActive && added && <span className="dcf-added-flash">✓ Ajouté</span>}
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Plat actif mis en avant sous le slider */}
        <div className="dcf-spotlight">
          <div className="dcf-spotlight-name">{active.name}</div>
          <div className="dcf-spotlight-price">{active.price}</div>
        </div>
      </div>

      <div className="dcf-nav">
        <button className="dcf-btn" onClick={prev}>&#8592; Précédent</button>
        <div className="dcf-dots">
          {items.map((_, i) => (
            <button key={i} className={`dcf-dot${i === current ? ' active' : ''}`} onClick={() => setCurrent(i)} />
          ))}
        </div>
        <button className="dcf-btn dcf-btn-primary" onClick={next}>Suivant &#8594;</button>
      </div>
    </div>
  );
}
