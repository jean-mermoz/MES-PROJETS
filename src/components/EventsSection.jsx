import { useState } from 'react';
import PaymentModal from './PaymentModal';
import { IconHeart, IconGift, IconBriefcase } from './Icons';
import { sendOrderEmail } from '../utils/sendEmail';
import { saveReservation } from '../utils/saveOrder';

const EVENTS = [
  {
    icon: <IconHeart/>,
    title: 'Mariages & Fiançailles',
    desc: 'Faites de votre jour J un moment inoubliable. Salle privatisée, décoration florale, menu gastronomique personnalisé et service traiteur haut de gamme.',
    img: 'https://images.unsplash.com/photo-1519741497674-611481863552?w=600&q=80',
    cap: 'Jusqu\'à 200 invités',
  },
  {
    icon: <IconGift/>,
    title: 'Anniversaires & Célébrations',
    desc: 'Surprenez vos proches avec une soirée mémorable. Espace privatisé, ambiance musicale, gâteau personnalisé et menu à la carte.',
    img: 'https://images.unsplash.com/photo-1530103862676-de8c9debad1d?w=600&q=80',
    cap: 'Jusqu\'à 80 invités',
  },
  {
    icon: <IconBriefcase/>,
    title: 'Séminaires & Corporate',
    desc: 'Organisez vos réunions d\'affaires dans un cadre élégant. Salle équipée, vidéoprojecteur, pause-café et déjeuner gastronomique inclus.',
    img: 'https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&q=80',
    cap: 'Jusqu\'à 50 personnes',
  },
];

const HEURES = ['08:00','09:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00','17:00','18:00','19:00','20:00','21:00'];
const DUREES = ['2 heures','3 heures','4 heures','6 heures','8 heures (journée)','Toute la journée + soirée'];

const PRIX_INVITES = {
  'Moins de 20':   { fourchette: '150 000 – 350 000 FCFA',       note: 'Espace lounge privatisé',           min: 150000  },
  '20 – 50':       { fourchette: '350 000 – 800 000 FCFA',       note: 'Salle principale privatisée',       min: 350000  },
  '50 – 100':      { fourchette: '800 000 – 1 500 000 FCFA',     note: 'Villa entière privatisée',          min: 800000  },
  '100 – 200':     { fourchette: '1 500 000 – 5 000 000 FCFA',   note: 'Villa + jardin + service traiteur', min: 1500000 },
  'Plus de 200':   { fourchette: 'Sur devis personnalisé',        note: 'Contactez-nous pour un devis',      min: 0       },
};

const fmt = (n) => n.toLocaleString('fr-FR') + ' FCFA';

export default function EventsSection() {
  const [open,   setOpen]   = useState(false);
  const [sent,   setSent]   = useState(false);
  const [paying, setPaying] = useState(false);
  const [form, setForm] = useState({
    nom: '', tel: '', email: '',
    type: '', date: '', heure: '', duree: '',
    invites: '', notes: '',
  });
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const today     = new Date().toISOString().split('T')[0];
  const prixInfo  = form.invites ? PRIX_INVITES[form.invites] : null;
  const acompte   = prixInfo?.min ? Math.round(prixInfo.min * 0.30) : 0;
  const needDevis = form.invites === 'Plus de 200';

  const submit = (e) => {
    e.preventDefault();
    if (needDevis) {
      const evData = {
        type:        'Demande de devis Événement',
        clientName:  form.nom,
        clientPhone: form.tel,
        clientEmail: form.email,
        details:     `Type : ${form.type} — ${form.invites} invités — Date : ${form.date} — ${form.heure} — Durée : ${form.duree}`,
        notes:       form.notes,
      };
      saveReservation(evData);
      sendOrderEmail({ ...evData, items: `Type : ${form.type} — ${form.invites} invités`, total: 'Sur devis' });
      setSent(true);
      setTimeout(() => { setSent(false); setOpen(false); resetForm(); }, 3200);
    } else {
      setPaying(true);
    }
  };

  const resetForm = () => setForm({ nom:'',tel:'',email:'',type:'',date:'',heure:'',duree:'',invites:'',notes:'' });

  const onPaySuccess = () => {
    const evData = {
      type:        'Réservation Événement (acompte payé)',
      clientName:  form.nom,
      clientPhone: form.tel,
      clientEmail: form.email,
      details:     `Type : ${form.type} — ${form.invites} invités — Date : ${form.date} — ${form.heure} — Durée : ${form.duree}`,
      notes:       form.notes,
      total:       `Acompte : ${fmt(acompte)}`,
    };
    saveReservation(evData);
    sendOrderEmail({ ...evData, items: `Type : ${form.type} — ${form.invites} invités` });
    setPaying(false);
    setSent(true);
    setTimeout(() => { setSent(false); setOpen(false); resetForm(); }, 3200);
  };

  return (
    <section className="events-section">
      <div className="container">
        <div className="section-header reveal">
          <span className="section-label label-mustard">Événements Privés</span>
          <h2 className="section-title">Privatisez la Villa</h2>
          <p className="section-sub">Un cadre d'exception pour vos moments qui comptent</p>
          <div className="accent-line line-mustard" />
        </div>

        <div className="events-grid">
          {EVENTS.map((ev, i) => (
            <div className="event-card reveal" key={i}>
              <div className="event-card-img">
                <img src={ev.img} alt={ev.title} loading="lazy" />
                <div className="event-card-overlay" />
              </div>
              <div className="event-card-body">
                <span className="event-icon">{ev.icon}</span>
                <h3 className="event-title">{ev.title}</h3>
                <p className="event-desc">{ev.desc}</p>
                <span className="event-cap">{ev.cap}</span>
              </div>
            </div>
          ))}
        </div>

        <div className="events-cta reveal">
          <p className="events-cta-text">
            Vous avez un projet ? Notre équipe vous accompagne de A à Z pour faire de votre événement un souvenir inoubliable.
          </p>
          <button className="btn events-btn" onClick={() => setOpen(true)}>
            Réserver la salle →
          </button>
        </div>
      </div>

      {paying && (
        <PaymentModal
          amount={acompte}
          description={`Acompte événement - ${form.type || 'Villa LTJ'}`}
          onSuccess={onPaySuccess}
          onClose={() => setPaying(false)}
        />
      )}

      {/* Modal réservation événement */}
      {open && (
        <>
          <div className="bm-overlay" onClick={() => setOpen(false)} />
          <div className="bm-modal ev-modal">
            <div className="ev-modal-header">
              <h2 className="ev-modal-title">Réserver pour votre Événement</h2>
              <p className="ev-modal-sub">Confirmation sous 24h · Acompte de 30% à la réservation</p>
              <button className="bm-close" style={{ position: 'absolute', top: 16, right: 16 }} onClick={() => setOpen(false)}>✕</button>
            </div>

            {sent ? (
              <div className="ev-sent">
                <div className="ev-sent-icon">✓</div>
                <h3>{needDevis ? 'Demande envoyée !' : 'Réservation confirmée !'}</h3>
                <p>{needDevis
                  ? 'Notre équipe vous contactera sous 48h avec un devis personnalisé.'
                  : 'Votre acompte a été reçu. Notre équipe vous contactera sous 24h.'
                }</p>
              </div>
            ) : (
              <div className="bm-body">
                <form onSubmit={submit} className="bm-form">

                  <div className="bm-row">
                    <div className="bm-group">
                      <label>Prénom & Nom</label>
                      <input type="text" placeholder="Jean Dupont" required value={form.nom} onChange={e => set('nom', e.target.value)} />
                    </div>
                    <div className="bm-group">
                      <label>Téléphone</label>
                      <input type="tel" placeholder="+225 07 XX XX XX XX" inputMode="tel" required value={form.tel} onChange={e => set('tel', e.target.value.replace(/[^\d+\s()\-]/g, ''))} />
                    </div>
                  </div>

                  <div className="bm-group">
                    <label>Email</label>
                    <input type="email" placeholder="votre@email.com" required value={form.email} onChange={e => set('email', e.target.value)} />
                  </div>

                  <div className="bm-group">
                    <label>Type d'événement</label>
                    <select required value={form.type} onChange={e => set('type', e.target.value)}>
                      <option value="" disabled>Sélectionner</option>
                      <option>Mariage / Fiançailles</option>
                      <option>Anniversaire</option>
                      <option>Séminaire / Corporate</option>
                      <option>Soirée privée</option>
                      <option>Baptême / Communion</option>
                      <option>Autre célébration</option>
                    </select>
                  </div>

                  <div className="bm-row">
                    <div className="bm-group">
                      <label>Date de l'événement</label>
                      <input type="date" required min={today} value={form.date} onChange={e => set('date', e.target.value)} />
                    </div>
                    <div className="bm-group">
                      <label>Heure de début</label>
                      <select required value={form.heure} onChange={e => set('heure', e.target.value)}>
                        <option value="" disabled>Sélectionner</option>
                        {HEURES.map(h => <option key={h}>{h}</option>)}
                      </select>
                    </div>
                  </div>

                  <div className="bm-row">
                    <div className="bm-group">
                      <label>Durée estimée</label>
                      <select required value={form.duree} onChange={e => set('duree', e.target.value)}>
                        <option value="" disabled>Sélectionner</option>
                        {DUREES.map(d => <option key={d}>{d}</option>)}
                      </select>
                    </div>
                    <div className="bm-group">
                      <label>Nombre d'invités</label>
                      <select required value={form.invites} onChange={e => set('invites', e.target.value)}>
                        <option value="" disabled>Sélectionner</option>
                        {Object.keys(PRIX_INVITES).map(k => <option key={k}>{k}</option>)}
                      </select>
                    </div>
                  </div>

                  {form.invites && PRIX_INVITES[form.invites] && (
                    <div className="ev-price-estimate">
                      <div className="ev-price-label">💰 Estimation tarifaire</div>
                      <div className="ev-price-amount">{PRIX_INVITES[form.invites].fourchette}</div>
                      <div className="ev-price-note">{PRIX_INVITES[form.invites].note}</div>
                    </div>
                  )}

                  <div className="bm-group">
                    <label>Description & souhaits particuliers</label>
                    <textarea rows={3} placeholder="Thème, ambiance, traiteur, décoration, demandes spéciales..." value={form.notes} onChange={e => set('notes', e.target.value)} />
                  </div>

                  <div className="ev-acompte-note">
                    {needDevis
                      ? '📋 Pour plus de 200 invités, notre équipe vous contactera pour établir un devis personnalisé.'
                      : acompte > 0
                        ? <>💳 Acompte de <strong>30 %</strong> = <strong>{fmt(acompte)}</strong> à payer maintenant pour confirmer.</>
                        : '💳 Un acompte de 30 % sera demandé pour confirmer votre réservation.'
                    }
                  </div>

                  <button type="submit" className="btn btn-mustard btn-full bm-submit">
                    {needDevis ? 'Envoyer la demande de devis →' : acompte > 0 ? `Payer l'acompte ${fmt(acompte)} →` : 'Confirmer ma Réservation →'}
                  </button>
                </form>
              </div>
            )}
          </div>
        </>
      )}
    </section>
  );
}
