import { useState, useCallback, useEffect, useRef } from 'react';
import { IconRestaurant, IconHotel, IconEvents, IconVilla } from './Icons';
import { useSiteContent } from '../context/SiteContentContext';

const PARTICLES = [
  { left: '7%',  s: 4, delay: '0s',   dur: '9s'  },
  { left: '16%', s: 6, delay: '2.5s', dur: '11s' },
  { left: '26%', s: 3, delay: '5.2s', dur: '8s'  },
  { left: '37%', s: 5, delay: '1s',   dur: '13s' },
  { left: '48%', s: 4, delay: '7s',   dur: '10s' },
  { left: '57%', s: 7, delay: '3.5s', dur: '9s'  },
  { left: '66%', s: 3, delay: '0.5s', dur: '12s' },
  { left: '75%', s: 5, delay: '4.2s', dur: '8s'  },
  { left: '84%', s: 4, delay: '6.3s', dur: '11s' },
  { left: '93%', s: 6, delay: '2s',   dur: '10s' },
];

const CARD_META = [
  { key: 'restaurant', Icon: IconRestaurant },
  { key: 'hotel',      Icon: IconHotel      },
  { key: 'evenements', Icon: IconEvents      },
  { key: 'villa',      Icon: IconVilla       },
];

export default function Hero({ view, setView }) {
  const { hero } = useSiteContent();
  const [mouse, setMouse] = useState({ x: 50, y: 50 });
  const videoWrapRef      = useRef(null);

  const choose = (mode) => {
    setView(mode);
    setTimeout(() => document.getElementById('content-start')?.scrollIntoView({ behavior: 'smooth' }), 80);
  };

  const handleMouseMove = useCallback((e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setMouse({
      x: ((e.clientX - rect.left) / rect.width)  * 100,
      y: ((e.clientY - rect.top)  / rect.height) * 100,
    });
  }, []);

  useEffect(() => {
    const onScroll = () => {
      if (videoWrapRef.current)
        videoWrapRef.current.style.transform = `translateY(${window.scrollY * 0.30}px)`;
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const cards = hero?.cards || {};

  return (
    <section className="hero" id="accueil" onMouseMove={handleMouseMove}>
      <div className="hero-video-wrap" ref={videoWrapRef}>
        <video className="hero-video" autoPlay loop muted playsInline
          poster="https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=1600&q=80">
          <source src={hero?.videoUrl || '/hero.mp4'} type="video/mp4" />
        </video>
        <div className="hero-overlay" style={{
          background: `
            radial-gradient(circle at ${mouse.x}% ${mouse.y}%, rgba(212,175,106,0.12) 0%, transparent 55%),
            linear-gradient(180deg, rgba(5,5,5,.55) 0%, rgba(5,5,5,.35) 45%, rgba(5,5,5,.70) 100%)
          `
        }} />
      </div>

      <div className="hero-particles" aria-hidden="true">
        {PARTICLES.map((p, i) => (
          <div key={i} className="hero-particle" style={{
            left: p.left, bottom: 0,
            width: p.s + 'px', height: p.s + 'px',
            animationDelay: p.delay, animationDuration: p.dur,
          }} />
        ))}
      </div>

      <div className="hero-top">
        <div className="hero-bienvenue">{hero?.bienvenue || 'Bienvenue à la Villa LTJ'}</div>
        <div className="hero-logo-main">VILLA LTJ</div>
        <div className="hero-logo-sub">{hero?.logoSub || 'Restaurant & Hôtel · Gastronomie Ivoiro-Camerounaise'}</div>
        <div className="hero-sep" />
      </div>

      <div className="choice-wrap">
        {CARD_META.map(({ key, Icon }) => {
          const c = cards[key] || {};
          const isActive = view === key;
          const barClass = key === 'evenements' ? 'choice-active-bar choice-active-bar-event'
                         : key === 'villa'      ? 'choice-active-bar choice-active-bar-gold'
                         : 'choice-active-bar';
          const lines = (c.title || '').split('\n');
          return (
            <button
              key={key}
              className={`choice-card choice-card-${key}${isActive ? ' choice-active' : ''}`}
              onClick={() => choose(key)}
            >
              <div className="choice-card-bg" />
              <div className="choice-card-content">
                <div className="choice-tag">
                  <span className="choice-emoji"><Icon /></span>
                  <span className="choice-label">&nbsp;{c.tag || key}</span>
                </div>
                <div className="choice-title">
                  {lines[0]}<br />{lines[1]}
                </div>
                <div className="choice-sub">{c.sub}</div>
                <div className="choice-btn">
                  Découvrir
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M5 12h14M12 5l7 7-7 7"/>
                  </svg>
                </div>
              </div>
              {isActive && <div className={barClass} />}
            </button>
          );
        })}
      </div>

      {!view && (
        <div className="hero-scroll">
          <span>Choisissez</span>
          <div className="scroll-line" />
        </div>
      )}
    </section>
  );
}
