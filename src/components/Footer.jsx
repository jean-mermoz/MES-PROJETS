import { IconInstagram, IconFacebook, IconMusic, IconMessage } from './Icons';
import { useSiteContent } from '../context/SiteContentContext';

function isOpenNow() {
  const now  = new Date();
  const h    = now.getUTCHours() + now.getUTCMinutes() / 60;
  const day  = now.getUTCDay();
  const closes = day === 0 ? 21 : 23;
  return h >= 12 && h < closes;
}

export default function Footer({ view, setView }) {
  const { footer, contact } = useSiteContent();
  const open = isOpenNow();

  const go     = (id) => (e) => { e.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' }); };
  const goMode = (mode) => (e) => { e.preventDefault(); setView(mode); window.scrollTo({ top: 0, behavior: 'smooth' }); };

  const phone   = contact?.phone   || '+225 07 00 00 00 00';
  const email   = contact?.email   || 'contact@villaltj.com';
  const address = contact?.address || "Quartier Résidentiel, Abidjan, Côte d'Ivoire";
  const hours   = contact?.hours   || [];

  const social = footer?.social || {};
  const SOCIALS = [
    { Icon: IconInstagram, label: 'Instagram', url: social.instagram },
    { Icon: IconFacebook,  label: 'Facebook',  url: social.facebook  },
    { Icon: IconMusic,     label: 'TikTok',    url: social.tiktok    },
    { Icon: IconMessage,   label: 'WhatsApp',  url: social.whatsapp  },
  ];

  return (
    <footer className="footer">
      <div className="footer-inner">

        <div className="footer-brand">
          <span className="nav-logo-main">VILLA LTJ</span>
          <span className="nav-logo-sub">Restaurant &amp; Hôtel · Gastronomie Ivoiro-Camerounaise</span>
          <div className="footer-exp-badge">
            ⭐ <strong>{footer?.experience || '15'} ans</strong> d&apos;expérience gastronomique
          </div>
          <p>{footer?.description || "Un lieu d'exception où la gastronomie ivoirienne et camerounaise se rencontre dans un cadre élégant."}</p>
          <div className="socials">
            {SOCIALS.map(({ Icon, label, url }) => (
              url ? (
                <a key={label} href={url} target="_blank" rel="noopener noreferrer" className="social-btn" aria-label={label}>
                  <Icon width="16" height="16"/>
                </a>
              ) : (
                <button key={label} className="social-btn" aria-label={label}>
                  <Icon width="16" height="16"/>
                </button>
              )
            ))}
          </div>
        </div>

        <div className="footer-col">
          <h4>Navigation</h4>
          <ul>
            <li><a href="#accueil"     onClick={go('accueil')}>Accueil</a></li>
            <li><a href="#menu"        onClick={go('menu')}>Notre Menu</a></li>
            <li><a href="#hotel"       onClick={go('hotel')}>L&apos;Hôtel</a></li>
            <li><a href="#reservation" onClick={go('reservation')}>Réservations</a></li>
            <li><a href="#temoignages" onClick={go('temoignages')}>Avis Clients</a></li>
          </ul>
        </div>

        <div className="footer-col">
          <h4>L&apos;Hôtel</h4>
          <ul>
            <li><a href="#hotel" onClick={go('hotel')}>Chambre Classique</a></li>
            <li><a href="#hotel" onClick={go('hotel')}>Suite Deluxe</a></li>
            <li><a href="#hotel" onClick={go('hotel')}>Suite Présidentielle</a></li>
            <li><a href="#">Spa &amp; Hammam</a></li>
            <li><a href="#">Piscine &amp; Terrasse</a></li>
          </ul>
        </div>

        <div className="footer-col footer-col-map">
          <h4>Nous Trouver</h4>
          <ul className="footer-contact">
            <li><span className="fc-icon">📍</span>{address.replace('\n', ', ')}</li>
            <li><span className="fc-icon">📞</span>{phone}</li>
            <li><span className="fc-icon">✉️</span>{email}</li>
            <li>
              <span className="fc-icon">🕐</span>
              <span>
                {hours.length > 0
                  ? hours.map((h, i) => <span key={i}>{h.day} : {h.time}{i < hours.length - 1 ? <br /> : null}</span>)
                  : 'Lun – Sam : 12h – 23h'
                }
              </span>
            </li>
            <li>
              <span className={`footer-status-badge${open ? ' open' : ' closed'}`}>
                <span className="footer-status-dot" />
                {open ? 'Ouvert maintenant' : "Fermé pour l'instant"}
              </span>
            </li>
          </ul>

          {footer?.mapEmbedUrl && (
            <div className="footer-map">
              <iframe
                title="Localisation VILLA LTJ"
                src={footer.mapEmbedUrl}
                loading="lazy"
                allowFullScreen
              />
            </div>
          )}
        </div>

      </div>

      <div className="footer-divider" />

      <div className="footer-bottom">
        <span>{footer?.copyright || '© 2026 VILLA LTJ — Tous droits réservés'}</span>
        <span>
          <a href="#">Politique de confidentialité</a>
          {' · '}
          <a href="#">Mentions légales</a>
          {' · '}
          <a href="#">CGU</a>
        </span>
      </div>
    </footer>
  );
}
