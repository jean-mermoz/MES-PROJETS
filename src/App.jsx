import { useState, useEffect, useRef } from 'react';
import Navbar         from './components/Navbar';
import Hero           from './components/Hero';
import RestaurantView from './components/RestaurantView';
import HotelView      from './components/HotelView';
import StatsBand      from './components/StatsBand';
import Testimonials   from './components/Testimonials';
import Newsletter     from './components/Newsletter';
import Footer         from './components/Footer';
import Modal          from './components/Modal';
import Confetti       from './components/Confetti';
import ScrollProgress from './components/ScrollProgress';
import SplashScreen    from './components/SplashScreen';
import VillaView       from './components/VillaView';
import EventsSection   from './components/EventsSection';
import FAQ             from './components/FAQ';
import ChefsSection    from './components/ChefsSection';

const WA_NUMBER = '225777414785';

export default function App() {
  const [view,         setView]         = useState(null);
  const [modal,        setModal]        = useState(null);
  const [preRoom,      setPreRoom]      = useState('');
  const [showConfetti, setShowConfetti] = useState(false);
  const [splashDone,   setSplashDone]   = useState(false);
  const contentRef = useRef(null);

  useEffect(() => {
    if (view && contentRef.current) {
      setTimeout(() => contentRef.current.scrollIntoView({ behavior: 'smooth' }), 100);
    }
  }, [view]);

  useEffect(() => {
    if (!view) return;
    let obs;
    const timer = setTimeout(() => {
      obs = new IntersectionObserver(
        (entries) => entries.forEach(e => {
          if (e.isIntersecting) { e.target.classList.add('visible'); obs.unobserve(e.target); }
        }),
        { threshold: 0.1 }
      );
      document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale').forEach(el => obs.observe(el));
    }, 500);
    return () => { clearTimeout(timer); obs?.disconnect(); };
  }, [view]);

  useEffect(() => {
    if (!modal) return;
    setShowConfetti(true);
    const t = setTimeout(() => setShowConfetti(false), 3800);
    return () => clearTimeout(t);
  }, [modal]);

  const handleBook = (roomName) => {
    setPreRoom(roomName);
    setTimeout(() => document.getElementById('hotelBooking')?.scrollIntoView({ behavior: 'smooth' }), 120);
  };

  return (
    <>
      {!splashDone && <SplashScreen onDone={() => setSplashDone(true)} />}

      <ScrollProgress />
      <Confetti active={showConfetti} />

      <Navbar view={view} setView={setView} />
      <Hero   view={view} setView={setView} />

      {view && (
        <div ref={contentRef} id="content-start">
          {view === 'restaurant'  && <RestaurantView onSuccess={setModal} />}
          {view === 'hotel'       && <HotelView onBook={handleBook} preRoom={preRoom} onSuccess={setModal} />}
          {view === 'evenements'  && <EventsSection />}
          {view === 'villa'       && <VillaView />}
          <StatsBand />
          <ChefsSection />
          <Testimonials />
          <FAQ />
          <Newsletter />
        </div>
      )}

      <Footer view={view} setView={setView} />
      <Modal type={modal} onClose={() => setModal(null)} />

      {/* Bouton message flottant */}
      <a
        href={`https://wa.me/${WA_NUMBER}?text=Bonjour%20VILLA%20LTJ%2C%20je%20souhaite%20faire%20une%20r%C3%A9servation`}
        target="_blank"
        rel="noopener noreferrer"
        className="wa-fab"
        aria-label="Discuter avec nous"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        </svg>
        <span className="wa-fab-label">Discuter avec nous</span>
      </a>
    </>
  );
}
