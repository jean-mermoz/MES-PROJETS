import { useState, useEffect } from 'react';
import { sendOrderEmail } from '../utils/sendEmail';
import { saveReservation } from '../utils/saveOrder';

const today    = new Date().toISOString().split('T')[0];
const tomorrow = new Date(Date.now() + 86400000).toISOString().split('T')[0];
const heures = ['12:00','12:30','13:00','13:30','19:00','19:30','20:00','20:30','21:00','21:30'];
const couverts = ['1 personne','2 personnes','3 personnes','4 personnes','5-6 personnes','7-10 personnes','10+ personnes (groupe)'];
const roomOptions = [
  'Chambre Classique — 75 000 FCFA/nuit',
  'Suite Deluxe — 120 000 FCFA/nuit',
  'Suite Présidentielle — 250 000 FCFA/nuit',
];

export default function Reservation({ preRoom, onSuccess }) {
  const [roomSel, setRoomSel] = useState('');

  useEffect(() => {
    if (preRoom) {
      const match = roomOptions.find(o => o.startsWith(preRoom));
      if (match) setRoomSel(match);
    }
  }, [preRoom]);

  const submit = (e, type) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const get = (name) => fd.get(name) || '';

    if (type === 'table') {
      const resData = {
        type:        'Réservation Table Restaurant',
        clientName:  `${get('prenom')} ${get('nom')}`,
        clientPhone: get('telephone'),
        clientEmail: get('email'),
        details:     `Date : ${get('date')} — Heure : ${get('heure')} — Couverts : ${get('couverts')}`,
        notes:       get('notes'),
      };
      saveReservation(resData);
      sendOrderEmail({ ...resData, items: '', total: '' });
    } else {
      const resData = {
        type:        'Réservation Chambre Hôtel',
        clientName:  `${get('prenom')} ${get('nom')}`,
        clientPhone: get('telephone'),
        clientEmail: get('email'),
        details:     `Chambre : ${roomSel} — Arrivée : ${get('arrivee')} — Départ : ${get('depart')} — ${get('adultes')}`,
        notes:       get('notes'),
      };
      saveReservation(resData);
      sendOrderEmail({ ...resData, items: roomSel, total: '' });
    }

    onSuccess(type);
    e.target.reset();
    if (type === 'chambre') setRoomSel('');
  };

  return (
    <section className="reservation-section" id="reservation">
      <div className="section-header">
        <span className="section-label label-mustard">Réservations</span>
        <h2 className="section-title title-dark">Votre Expérience VILLA LTJ</h2>
        <p className="section-sub sub-dark">
          Table au restaurant ou chambre d&apos;hôtel — réservez en quelques secondes, nous confirmons sous 2h
        </p>
        <div className="accent-line line-mustard" />
      </div>

      <div className="res-grid">

        {/* Restaurant */}
        <div className="res-panel">
          <div className="res-head">
            <div className="res-icon">🍽️</div>
            <h3>Réserver une Table</h3>
          </div>
          <form onSubmit={(e) => submit(e, 'table')}>
            <div className="form-row">
              <div className="form-group">
                <label>Prénom</label>
                <input name="prenom" type="text" placeholder="Votre prénom" required />
              </div>
              <div className="form-group">
                <label>Nom</label>
                <input name="nom" type="text" placeholder="Votre nom" required />
              </div>
            </div>
            <div className="form-group">
              <label>Email</label>
              <input name="email" type="email" placeholder="votre@email.com" required />
            </div>
            <div className="form-group">
              <label>Téléphone</label>
              <input name="telephone" type="tel" placeholder="+225 07 XX XX XX XX" inputMode="tel" required onInput={e => { e.target.value = e.target.value.replace(/[^\d+\s()\-]/g, ''); }} />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Date</label>
                <input name="date" type="date" required min={today} />
              </div>
              <div className="form-group">
                <label>Heure</label>
                <select name="heure" required defaultValue="">
                  <option value="" disabled>Sélectionner</option>
                  {heures.map(h => <option key={h}>{h}</option>)}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Nombre de couverts</label>
              <select name="couverts" required defaultValue="">
                <option value="" disabled>Sélectionner</option>
                {couverts.map(c => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label>Demande spéciale (optionnel)</label>
              <textarea name="notes" placeholder="Allergie alimentaire, occasion spéciale, menu végétarien..." />
            </div>
            <button type="submit" className="btn btn-mustard btn-full">Confirmer la Réservation</button>
          </form>
        </div>

        {/* Hôtel */}
        <div className="res-panel" id="hotelBooking">
          <div className="res-head">
            <div className="res-icon">🏨</div>
            <h3>Réserver une Chambre</h3>
          </div>
          <form onSubmit={(e) => submit(e, 'chambre')}>
            <div className="form-row">
              <div className="form-group">
                <label>Prénom</label>
                <input name="prenom" type="text" placeholder="Votre prénom" required />
              </div>
              <div className="form-group">
                <label>Nom</label>
                <input name="nom" type="text" placeholder="Votre nom" required />
              </div>
            </div>
            <div className="form-group">
              <label>Email</label>
              <input name="email" type="email" placeholder="votre@email.com" required />
            </div>
            <div className="form-group">
              <label>Téléphone</label>
              <input name="telephone" type="tel" placeholder="+225 07 XX XX XX XX" inputMode="tel" required onInput={e => { e.target.value = e.target.value.replace(/[^\d+\s()\-]/g, ''); }} />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Arrivée</label>
                <input name="arrivee" type="date" required min={today} />
              </div>
              <div className="form-group">
                <label>Départ</label>
                <input name="depart" type="date" required min={tomorrow} />
              </div>
            </div>
            <div className="form-group">
              <label>Type de chambre</label>
              <select name="chambre" required value={roomSel} onChange={e => setRoomSel(e.target.value)}>
                <option value="" disabled>Sélectionner</option>
                {roomOptions.map(r => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label>Adultes</label>
              <select name="adultes" defaultValue="2 adultes">
                {['1 adulte','2 adultes','3 adultes','4 adultes'].map(a => <option key={a}>{a}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label>Demande spéciale (optionnel)</label>
              <textarea name="notes" placeholder="Lit bébé, arrivée tardive, occasion particulière..." />
            </div>
            <button type="submit" className="btn btn-mustard btn-full">Réserver la Chambre</button>
          </form>
        </div>

      </div>
    </section>
  );
}
