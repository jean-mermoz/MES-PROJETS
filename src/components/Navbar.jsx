import { useState, useEffect } from 'react';

export default function Navbar({ view, setView }) {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen]         = useState(false);

  useEffect(() => {
    const fn = () => setScrolled(window.scrollY > 80);
    window.addEventListener('scroll', fn, { passive: true });
    return () => window.removeEventListener('scroll', fn);
  }, []);

  const go = (id) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
    setOpen(false);
  };

  return (
    <nav className={`navbar${scrolled ? ' scrolled' : ''}`}>
      {/* Logo — retour accueil */}
      <button className="nav-logo-btn" onClick={() => { setView(null); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>
        <span className="nav-logo-main">VILLA LTJ</span>
        <span className="nav-logo-sub">Restaurant &amp; Hôtel</span>
      </button>

      {/* Liens selon le contexte */}
      <ul className={`nav-links${open ? ' open' : ''}`}>
        {view === 'restaurant' && <>
          <li><a href="#menu"        onClick={() => go('menu')}>Menu</a></li>
          <li><a href="#reservation" onClick={() => go('reservation')}>Réserver</a></li>
        </>}
        {view === 'hotel' && <>
          <li><a href="#hotel"       onClick={() => go('hotel')}>Chambres</a></li>
          <li><a href="#hotelBooking" onClick={() => go('hotelBooking')}>Réserver</a></li>
        </>}
        {!view && <>
          <li><a href="#accueil" onClick={() => go('accueil')}>Accueil</a></li>
        </>}

        {/* Switcher de mode */}
        {view === 'restaurant' && (
          <li>
            <button className="nav-switch" onClick={() => { setView('hotel'); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>
              🏨 Hôtel
            </button>
          </li>
        )}
        {view === 'hotel' && (
          <li>
            <button className="nav-switch" onClick={() => { setView('restaurant'); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>
              🍽️ Restaurant
            </button>
          </li>
        )}
      </ul>

      <button className="burger" onClick={() => setOpen(!open)} aria-label="Menu">
        <span /><span /><span />
      </button>
    </nav>
  );
}
