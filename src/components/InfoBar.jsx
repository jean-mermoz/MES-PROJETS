import { useSiteContent } from '../context/SiteContentContext';

function isOpenNow(hours) {
  if (!hours?.length) return false;
  const now = new Date();
  const h = now.getHours();
  const d = now.getDay();
  if (d === 0) return h >= 12 && h < 21;
  if (d === 6) return h >= 11 && h < 23;
  return (h >= 11 && h < 14) || (h >= 18 && h < 23);
}

export default function InfoBar() {
  const { contact } = useSiteContent();
  const open = isOpenNow(contact?.hours);

  const phone   = contact?.phone   || '+225 07 00 00 00 00';
  const email   = contact?.email   || 'contact@villaltj.com';
  const address = contact?.address || "Boulevard de la Corniche, Cocody\nAbidjan, Côte d'Ivoire";
  const mapsUrl = contact?.mapsUrl || 'https://maps.google.com';
  const hours   = contact?.hours   || [];

  return (
    <section className="infobar-section">
      <div className="container">
        <div className="infobar-grid">

          <div className="infobar-block reveal">
            <div className="infobar-icon">🕐</div>
            <div>
              <h3 className="infobar-title">Horaires d&apos;ouverture</h3>
              <div className={`open-badge ${open ? 'open-now' : 'closed-now'}`}>
                {open ? '● Ouvert maintenant' : '● Fermé actuellement'}
              </div>
              <ul className="hours-list">
                {hours.map((h, i) => (
                  <li key={i}>
                    <span className="hours-day">{h.day}</span>
                    <span className="hours-time">{h.time}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="infobar-block reveal reveal-d1">
            <div className="infobar-icon">📍</div>
            <div>
              <h3 className="infobar-title">Nous trouver</h3>
              <p className="infobar-addr" style={{ whiteSpace: 'pre-line' }}>{address}</p>
              <a href={mapsUrl} target="_blank" rel="noopener noreferrer" className="infobar-map-link">
                Voir sur Google Maps →
              </a>
            </div>
          </div>

          <div className="infobar-block reveal reveal-d2">
            <div className="infobar-icon">📞</div>
            <div>
              <h3 className="infobar-title">Contact</h3>
              <a href={`tel:${phone.replace(/\s/g, '')}`} className="infobar-phone">{phone}</a>
              <p className="infobar-contact-sub">Réservations &amp; renseignements</p>
              <a href={`mailto:${email}`} className="infobar-email">{email}</a>
            </div>
          </div>

        </div>
      </div>
    </section>
  );
}
