import { useState } from 'react';
import { useSiteContent } from '../context/SiteContentContext';

export default function Newsletter() {
  const { newsletter } = useSiteContent();
  const [email, setEmail] = useState('');
  const [done,  setDone]  = useState(false);

  const submit = (e) => {
    e.preventDefault();
    setDone(true);
    setEmail('');
    setTimeout(() => setDone(false), 5000);
  };

  return (
    <section className="newsletter-section">
      <span className="section-label label-gold">{newsletter?.sectionLabel || 'Restez Connecté'}</span>
      <h2>{newsletter?.title || 'Offres Exclusives & Événements'}</h2>
      <p>{newsletter?.subtitle || 'Recevez nos menus du mois, promotions hôtel, soirées thématiques et dîners privés en avant-première'}</p>

      {done ? (
        <div className="nl-success">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" width="20" height="20">
            <polyline points="20 6 9 17 4 12"/>
          </svg>
          {newsletter?.successMsg || 'Merci ! Vous recevrez bientôt nos offres exclusives.'}
        </div>
      ) : (
        <form className="nl-form" onSubmit={submit}>
          <input
            type="email"
            placeholder="Votre adresse email..."
            value={email}
            onChange={e => setEmail(e.target.value)}
            required
          />
          <button type="submit">{newsletter?.buttonText || "S'inscrire"}</button>
        </form>
      )}
    </section>
  );
}
