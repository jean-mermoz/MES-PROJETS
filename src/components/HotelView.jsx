import { useState } from 'react';
import { IconHotel, IconCoffee, IconShield } from './Icons';
import { roomsData } from '../data/menuData';
import { useData } from '../context/DataContext';
import { saveReservation } from '../utils/saveOrder';
import { sendOrderEmail } from '../utils/sendEmail';

const parsePrice = (str) => parseInt(String(str).replace(/[^\d]/g, ''), 10) || 0;
const fmt = (n) => n.toLocaleString('fr-FR') + ' FCFA';

const HEURES_ARRIVEE = [
  '01:00','02:00','03:00','04:00','05:00','06:00',
  '07:00','08:00','09:00','10:00','11:00','12:00',
  '13:00','14:00','15:00','16:00','17:00','18:00',
  '19:00','20:00','21:00','22:00','23:00','00:00',
];

const today    = new Date().toISOString().split('T')[0];
const tomorrow = new Date(Date.now() + 86400000).toISOString().split('T')[0];

export default function HotelView({ onSuccess }) {
  const { galleryData } = useData();
  const [quantities, setQuantities] = useState({});
  const [booking,    setBooking]    = useState(false);
  const [arrival,    setArrival]    = useState('');
  const [done,       setDone]       = useState(false);

  const changeQty = (name, delta) => {
    setQuantities(prev => {
      const next = Math.max(0, (prev[name] || 0) + delta);
      if (next === 0) { const { [name]: _, ...rest } = prev; return rest; }
      return { ...prev, [name]: next };
    });
  };

  const selectedRooms = roomsData.filter(r => quantities[r.name] > 0);
  const totalRooms    = Object.values(quantities).reduce((s, q) => s + q, 0);
  const totalPrice    = selectedRooms.reduce((s, r) => s + parsePrice(r.price) * quantities[r.name], 0);

  const submit = async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const get = (k) => fd.get(k) || '';

    const roomsLabel = selectedRooms.map(r => `${quantities[r.name]}× ${r.name}`).join(', ');
    const resData = {
      type:        'Réservation Chambre Hôtel',
      clientName:  `${get('prenom')} ${get('nom')}`,
      clientPhone: get('telephone'),
      clientEmail: get('email'),
      details:     `Chambres : ${roomsLabel} — Arrivée : ${get('arrivee')} — Départ : ${get('depart')} — Heure : ${get('heure_arrivee')} — ${get('adultes')} adulte(s), ${get('enfants')} enfant(s)`,
      total:       fmt(totalPrice) + ' / nuit',
      notes:       get('notes'),
    };

    await saveReservation(resData);
    sendOrderEmail({ ...resData, items: roomsLabel });

    setDone(true);
    e.target.reset();
    setTimeout(() => {
      setDone(false);
      setBooking(false);
      setQuantities({});
      onSuccess('chambre');
    }, 2500);
  };

  return (
    <>
      {/* Trust */}
      <div className="trust">
        <div className="trust-grid">
          {[
            { icon: <IconHotel/>,  title: 'Hôtel 4 Étoiles',       desc: 'Chambres décorées avec soin, service personnalisé et confort premium' },
            { icon: <IconCoffee/>, title: 'Petit-déjeuner Inclus',  desc: 'Buffet ivoiro-camerounais chaque matin — fruits, viennoiseries, plats chauds' },
            { icon: <IconShield/>, title: 'Réservation Sécurisée',  desc: 'Annulation gratuite 48h avant · Confirmation sous 2h garantie' },
          ].map((it, i) => (
            <div className="trust-item" key={i}>
              <div className="trust-icon">{it.icon}</div>
              <div className="trust-text"><h4>{it.title}</h4><p>{it.desc}</p></div>
            </div>
          ))}
        </div>
      </div>

      {/* Chambres */}
      <section className="hotel-section" id="hotel">
        <div className="container">
          <div className="section-header reveal">
            <span className="section-label label-blue">Notre Hôtel</span>
            <h2 className="section-title">Chambres &amp; Suites</h2>
            <p className="section-sub">Confort 4 étoiles, décoration africaine authentique — choisissez votre suite idéale</p>
            <div className="accent-line line-blue" />
          </div>

          <div className="rooms-grid">
            {roomsData.map((room, i) => {
              const qty = quantities[room.name] || 0;
              return (
                <div className="room-card reveal" key={i}>
                  <div className="room-card-img">
                    <img src={room.img} alt={room.name} loading="lazy" />
                    <div className="room-tag">{room.tag}</div>
                  </div>
                  <div className="room-card-body">
                    <h3>{room.name}</h3>
                    <p>{room.desc}</p>
                    <div className="amenities">
                      {room.amenities.map((a, j) => <span className="amenity" key={j}>{a}</span>)}
                    </div>
                    <div className="room-footer">
                      <div>
                        <div className="room-price">{room.price}</div>
                        <div className="room-price-sub">{room.sub}</div>
                      </div>
                      {qty === 0 ? (
                        <button className="btn btn-blue" onClick={() => changeQty(room.name, 1)}>
                          Ajouter +
                        </button>
                      ) : (
                        <div className="room-qty-ctrl">
                          <button className="qty-btn qty-btn-blue" onClick={() => changeQty(room.name, -1)}>−</button>
                          <span className="qty-val">{qty}</span>
                          <button className="qty-btn qty-btn-blue" onClick={() => changeQty(room.name, 1)}>+</button>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Galerie */}
      <div className="gallery-strip">
        {galleryData.map((item, i) => (
          <img key={item.id ?? i} src={item.img} alt={item.alt || ''} loading="lazy" />
        ))}
      </div>

      {/* Barre de réservation flottante */}
      {totalRooms > 0 && (
        <div className="hotel-cart-bar">
          <div className="hotel-cart-bar-info">
            <span className="hotel-cart-bar-count">
              🏨 {totalRooms} chambre{totalRooms > 1 ? 's' : ''} sélectionnée{totalRooms > 1 ? 's' : ''}
            </span>
            <span className="hotel-cart-bar-total">{fmt(totalPrice)} / nuit</span>
          </div>
          <button className="btn btn-blue" onClick={() => setBooking(true)}>
            Réserver →
          </button>
        </div>
      )}

      {/* Modal de réservation */}
      {booking && (
        <>
          <div className="bm-overlay" onClick={() => { if (!done) setBooking(false); }} />
          <div className="bm-modal">

            <div className="bm-header">
              <img src={selectedRooms[0]?.img} alt="" className="bm-header-img" />
              <div className="bm-header-overlay">
                <button className="bm-close" onClick={() => setBooking(false)} disabled={done}>✕</button>
                <div className="bm-header-info">
                  <span className="bm-tag">{totalRooms} chambre{totalRooms > 1 ? 's' : ''}</span>
                  <h2 className="bm-room-name">Récapitulatif</h2>
                  <span className="bm-room-price">{fmt(totalPrice)} <small>/ nuit</small></span>
                </div>
              </div>
            </div>

            <div className="bm-body">

              {done ? (
                <div style={{ textAlign: 'center', padding: '48px 24px' }}>
                  <div style={{ fontSize: 56, marginBottom: 16 }}>✅</div>
                  <h3 style={{ fontFamily: 'Playfair Display, serif', marginBottom: 8 }}>Réservation confirmée !</h3>
                  <p style={{ color: '#6b7280' }}>Nous reviendrons vers vous sous 2h pour confirmer votre séjour.</p>
                </div>
              ) : (
                <>
                  <div className="bm-rooms-recap">
                    {selectedRooms.map(room => (
                      <div className="bm-room-line" key={room.name}>
                        <span>{quantities[room.name]}× {room.name}</span>
                        <span className="bm-room-line-price">{fmt(parsePrice(room.price) * quantities[room.name])}</span>
                      </div>
                    ))}
                    <div className="bm-room-line bm-room-total">
                      <span>Total / nuit</span>
                      <span className="bm-room-line-price">{fmt(totalPrice)}</span>
                    </div>
                  </div>

                  <h3 className="bm-form-title">Informations de réservation</h3>
                  <form onSubmit={submit} className="bm-form">

                    <div className="bm-row">
                      <div className="bm-group">
                        <label>Prénom</label>
                        <input name="prenom" type="text" placeholder="Votre prénom" required />
                      </div>
                      <div className="bm-group">
                        <label>Nom</label>
                        <input name="nom" type="text" placeholder="Votre nom" required />
                      </div>
                    </div>

                    <div className="bm-row">
                      <div className="bm-group">
                        <label>Email</label>
                        <input name="email" type="email" placeholder="votre@email.com" required />
                      </div>
                      <div className="bm-group">
                        <label>Téléphone</label>
                        <input name="telephone" type="tel" placeholder="+225 07 XX XX XX XX" inputMode="tel" required onInput={e => { e.target.value = e.target.value.replace(/[^\d+\s()\-]/g, ''); }} />
                      </div>
                    </div>

                    <div className="bm-row">
                      <div className="bm-group">
                        <label>Date d&apos;arrivée</label>
                        <input name="arrivee" type="date" required min={today} value={arrival} onChange={e => setArrival(e.target.value)} />
                      </div>
                      <div className="bm-group">
                        <label>Date de départ</label>
                        <input name="depart" type="date" required min={arrival || tomorrow} />
                      </div>
                    </div>

                    <div className="bm-row">
                      <div className="bm-group">
                        <label>Heure d&apos;arrivée estimée</label>
                        <select name="heure_arrivee" defaultValue="">
                          <option value="" disabled>Sélectionner</option>
                          {HEURES_ARRIVEE.map(h => <option key={h}>{h}</option>)}
                        </select>
                      </div>
                      <div className="bm-row bm-row-inner">
                        <div className="bm-group">
                          <label>Adultes</label>
                          <select name="adultes" defaultValue="2">
                            {['1','2','3','4'].map(n => <option key={n}>{n}</option>)}
                          </select>
                        </div>
                        <div className="bm-group">
                          <label>Enfants</label>
                          <select name="enfants" defaultValue="0">
                            {['0','1','2','3'].map(n => <option key={n}>{n}</option>)}
                          </select>
                        </div>
                      </div>
                    </div>

                    <div className="bm-group">
                      <label>Demande spéciale (optionnel)</label>
                      <textarea name="notes" rows={3} placeholder="Lit bébé, arrivée tardive, occasion particulière, allergie..." />
                    </div>

                    <div className="bm-amenities-recap">
                      {selectedRooms.flatMap(r => r.amenities).filter((a, i, arr) => arr.indexOf(a) === i).map((a, i) => (
                        <span key={i} className="amenity">✓ {a}</span>
                      ))}
                    </div>

                    <button type="submit" className="btn btn-blue btn-full bm-submit">
                      Confirmer la Réservation
                    </button>
                    <p className="bm-cancel-note">Annulation gratuite 48h avant l&apos;arrivée · Confirmation sous 2h</p>
                  </form>
                </>
              )}
            </div>

          </div>
        </>
      )}
    </>
  );
}
