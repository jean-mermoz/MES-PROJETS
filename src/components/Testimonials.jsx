import { useState, useEffect, useRef } from 'react';
import { useData } from '../context/DataContext';

const AVATARS = [
  'https://i.pravatar.cc/80?img=60',
  'https://i.pravatar.cc/80?img=61',
  'https://i.pravatar.cc/80?img=62',
  'https://i.pravatar.cc/80?img=63',
  'https://i.pravatar.cc/80?img=64',
];

export default function Testimonials() {
  const { testimonialsData } = useData();
  const baseItems = (testimonialsData || []).filter(t => !t.hidden);
  const [items,   setItems]   = useState(baseItems);
  const [active,  setActive]  = useState(0);
  const [animKey, setAnimKey] = useState(0);
  const [showForm, setShowForm] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [form, setForm] = useState({ name: '', origin: '', stars: 5, text: '' });
  const timer = useRef(null);

  const go = (next) => {
    setActive(next);
    setAnimKey(k => k + 1);
    clearInterval(timer.current);
    timer.current = setInterval(autoNext, 5500);
  };

  const autoNext = () => {
    setActive(a => (a + 1) % items.length);
    setAnimKey(k => k + 1);
  };

  useEffect(() => {
    timer.current = setInterval(autoNext, 5500);
    return () => clearInterval(timer.current);
  }, [items.length]);

  // Sync carousel when admin data finishes loading.
  useEffect(() => {
    setItems((testimonialsData || []).filter(t => !t.hidden));
    setActive(0);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [testimonialsData]);

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const submitReview = (e) => {
    e.preventDefault();
    const newItem = {
      stars: form.stars,
      text: form.text,
      name: form.name,
      origin: form.origin || 'Côte d\'Ivoire',
      avatar: AVATARS[items.length % AVATARS.length],
    };
    setItems(prev => [...prev, newItem]);
    setSubmitted(true);
    setTimeout(() => {
      setSubmitted(false);
      setShowForm(false);
      setForm({ name: '', origin: '', stars: 5, text: '' });
      go(items.length); // aller sur le nouvel avis
    }, 2200);
  };

  const t = items[active] || items[0];

  if (!t) return null;

  return (
    <section className="testimonials-section" id="temoignages">
      <div className="section-header reveal">
        <span className="section-label label-gold">Témoignages</span>
        <h2 className="section-title title-light">Ils ont vécu VILLA LTJ</h2>
        <p className="section-sub sub-light">L&apos;avis de nos clients est notre plus belle récompense</p>
        <div className="accent-line line-gold" />
      </div>

      <div className="testi-carousel-wrap container">
        <button className="testi-arrow testi-prev" onClick={() => go((active - 1 + items.length) % items.length)} aria-label="Précédent">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="15 18 9 12 15 6"/></svg>
        </button>

        <div className="testi-stage">
          <div key={animKey} className="testi-card testi-slide-in">
            <div className="testi-quote">&ldquo;</div>
            <div className="stars">{'★'.repeat(t.stars)}{'☆'.repeat(5 - t.stars)}</div>
            <p className="testi-text">{t.text}</p>
            <div className="testi-author">
              <img className="testi-avatar" src={t.avatar} alt={t.name} />
              <div>
                <span className="testi-name">{t.name}</span>
                <span className="testi-origin">{t.origin}</span>
              </div>
            </div>
          </div>
        </div>

        <button className="testi-arrow testi-next" onClick={() => go((active + 1) % items.length)} aria-label="Suivant">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="9 18 15 12 9 6"/></svg>
        </button>
      </div>

      <div className="testi-dots">
        {items.map((_, i) => (
          <button key={i} className={`testi-dot${active === i ? ' active' : ''}`} onClick={() => go(i)} aria-label={`Avis ${i + 1}`} />
        ))}
      </div>

      {/* Bouton laisser un avis */}
      <div className="testi-cta">
        <button className="btn testi-review-btn" onClick={() => setShowForm(v => !v)}>
          {showForm ? 'Annuler' : '✦ Laisser mon avis'}
        </button>
      </div>

      {/* Formulaire d'avis */}
      {showForm && (
        <div className="testi-form-wrap container">
          {submitted ? (
            <div className="testi-form-thanks">
              <div className="testi-form-check">✓</div>
              <p>Merci pour votre avis ! Il apparaît maintenant dans le carousel.</p>
            </div>
          ) : (
            <form className="testi-form" onSubmit={submitReview}>
              <h3 className="testi-form-title">Partagez votre expérience</h3>

              {/* Étoiles cliquables */}
              <div className="testi-form-stars">
                <label>Note</label>
                <div className="star-picker">
                  {[1,2,3,4,5].map(n => (
                    <button
                      key={n}
                      type="button"
                      className={`star-pick${n <= form.stars ? ' lit' : ''}`}
                      onClick={() => set('stars', n)}
                      aria-label={`${n} étoile${n > 1 ? 's' : ''}`}
                    >★</button>
                  ))}
                </div>
              </div>

              <div className="testi-form-row">
                <div className="testi-form-group">
                  <label>Prénom & Nom <span>*</span></label>
                  <input required placeholder="Jean Dupont" value={form.name} onChange={e => set('name', e.target.value)} />
                </div>
                <div className="testi-form-group">
                  <label>Ville / Pays</label>
                  <input placeholder="Abidjan, Côte d'Ivoire" value={form.origin} onChange={e => set('origin', e.target.value)} />
                </div>
              </div>

              <div className="testi-form-group">
                <label>Votre avis <span>*</span></label>
                <textarea
                  required
                  rows={4}
                  placeholder="Décrivez votre expérience à VILLA LTJ..."
                  value={form.text}
                  onChange={e => set('text', e.target.value)}
                />
              </div>

              <button type="submit" className="btn btn-mustard btn-full">
                Publier mon avis →
              </button>
            </form>
          )}
        </div>
      )}
    </section>
  );
}
