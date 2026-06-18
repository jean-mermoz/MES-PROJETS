import { useState } from 'react';
import { sendOrderEmail } from '../utils/sendEmail';
import { saveOrder } from '../utils/saveOrder';

const parsePrice = (str) => parseInt(String(str).replace(/[^\d]/g, ''), 10) || 0;
const fmt = (n) => n.toLocaleString('fr-FR') + ' FCFA';

const TABLES = ['Table 1', 'Table 2', 'Table 3', 'Table 4', 'Table 5', 'Table 6', 'Table 7', 'Table 8'];

export default function Cart({ items, onUpdateQty, onRemove, onClose, onSuccess }) {
  const [type,       setType]       = useState('livraison');
  const [form,       setForm]       = useState({ name: '', phone: '', email: '', address: '', table: '', notes: '' });
  const [geoLoading, setGeoLoading] = useState(false);
  const [geoError,   setGeoError]   = useState('');

  const total = items.reduce((s, it) => s + parsePrice(it.price) * it.qty, 0);
  const count = items.reduce((s, it) => s + it.qty, 0);
  const set   = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const geolocate = () => {
    if (!navigator.geolocation) { setGeoError("Géolocalisation non supportée"); return; }
    setGeoLoading(true);
    setGeoError('');
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const r = await fetch(
            `https://nominatim.openstreetmap.org/reverse?format=json&lat=${pos.coords.latitude}&lon=${pos.coords.longitude}`,
            { headers: { 'Accept-Language': 'fr' } }
          );
          const d = await r.json();
          const addr = d.display_name || `${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`;
          set('address', addr);
        } catch {
          set('address', `${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`);
        }
        setGeoLoading(false);
      },
      () => { setGeoError("Localisation refusée"); setGeoLoading(false); }
    );
  };

  const submit = async (e) => {
    e.preventDefault();
    const orderType = type === 'livraison' ? 'Commande Livraison' : 'Commande Sur Table';
    const details   = type === 'livraison' ? `Adresse : ${form.address}` : `Table : ${form.table}`;
    const orderData = {
      type:        orderType,
      clientName:  form.name,
      clientPhone: form.phone,
      clientEmail: form.email,
      items:       items.map(it => ({ name: it.name, price: it.price, qty: it.qty })),
      total:       fmt(total),
      details,
      notes:       form.notes,
    };
    await saveOrder(orderData);
    sendOrderEmail({ ...orderData, items: items.map(it => `${it.name} x${it.qty} — ${it.price}`).join('\n') });
    onClose();
    onSuccess(type);
  };

  return (
    <>
      <div className="cart-overlay" onClick={onClose} />
      <div className="cart-drawer">

        <div className="cart-drawer-header">
          <div>
            <h3 className="cart-title">Mon Panier</h3>
            <p className="cart-count">{count} article{count > 1 ? 's' : ''}</p>
          </div>
          <button className="cat-panel-close" onClick={onClose}>✕</button>
        </div>

        {items.length === 0 ? (
          <div className="cart-empty">
            <div className="cart-empty-icon">🛒</div>
            <p>Votre panier est vide</p>
          </div>
        ) : (
          <div className="cart-body">
            <div className="cart-items">
              {items.map((it, i) => (
                <div className="cart-item" key={i}>
                  <div className="cart-item-img">
                    <img src={it.img} alt={it.name} />
                  </div>
                  <div className="cart-item-info">
                    <div className="cart-item-name">{it.name}</div>
                    {it.desc && <div className="cart-item-desc">{it.desc}</div>}
                    <div className="cart-item-bottom">
                      <div className="cart-item-bottom-row">
                        <div className="cart-item-unit">{it.price} / unité</div>
                        <div className="cart-item-qty">
                          <button className="qty-btn" onClick={() => it.qty === 1 ? onRemove(i) : onUpdateQty(i, it.qty - 1)}>−</button>
                          <span className="qty-val">{it.qty}</span>
                          <button className="qty-btn" onClick={() => onUpdateQty(i, it.qty + 1)}>+</button>
                        </div>
                      </div>
                      <div className="cart-item-bottom-row">
                        <span style={{ fontSize: '.72rem', color: 'var(--gray-md)' }}>Total</span>
                        <div className="cart-item-price">{fmt(parsePrice(it.price) * it.qty)}</div>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="cart-footer">
              <div className="cart-total">
                <span>Total commande</span>
                <span className="cart-total-price">{fmt(total)}</span>
              </div>

              <div className="order-type">
                <button
                  type="button"
                  className={`order-type-btn${type === 'livraison' ? ' active' : ''}`}
                  onClick={() => setType('livraison')}
                >🛵 Livraison</button>
                <button
                  type="button"
                  className={`order-type-btn${type === 'table' ? ' active' : ''}`}
                  onClick={() => setType('table')}
                >🍽️ Sur Table</button>
              </div>

              <form className="cart-form" onSubmit={submit}>
                <div className="cf-row">
                  <div className="cf-group">
                    <label>Prénom & Nom</label>
                    <input required placeholder="Jean Dupont" value={form.name} onChange={e => set('name', e.target.value)} />
                  </div>
                  <div className="cf-group">
                    <label>Téléphone</label>
                    <input required placeholder="+225 07 XX XX XX" inputMode="tel" value={form.phone} onChange={e => set('phone', e.target.value.replace(/[^\d+\s()\-]/g, ''))} />
                  </div>
                </div>
                <div className="cf-group">
                  <label>Email (optionnel — pour votre confirmation)</label>
                  <input type="email" placeholder="votre@email.com" value={form.email} onChange={e => set('email', e.target.value)} />
                </div>

                {type === 'livraison' ? (
                  <div className="cf-group">
                    <label>Adresse de livraison</label>
                    <div className="geo-field">
                      <input
                        required
                        placeholder="Quartier, Rue, Numéro..."
                        value={form.address}
                        onChange={e => set('address', e.target.value)}
                      />
                      <button type="button" className="geo-btn" onClick={geolocate} disabled={geoLoading} title="Utiliser ma position">
                        {geoLoading ? <span className="geo-spin">⟳</span> : '📍'}
                      </button>
                    </div>
                    {geoError && <p className="geo-error">{geoError}</p>}
                  </div>
                ) : (
                  <div className="cf-group">
                    <label>Numéro de table</label>
                    <select required value={form.table} onChange={e => set('table', e.target.value)}>
                      <option value="" disabled>Choisir une table</option>
                      {TABLES.map(t => <option key={t}>{t}</option>)}
                    </select>
                  </div>
                )}

                <div className="cf-group">
                  <label>Instructions (optionnel)</label>
                  <textarea
                    rows={2}
                    placeholder="Allergie, cuisson, demande particulière..."
                    value={form.notes}
                    onChange={e => set('notes', e.target.value)}
                  />
                </div>

                <button type="submit" className="btn btn-mustard btn-full cart-submit">
                  {type === 'livraison' ? '🛵 Commander — Livraison' : '🍽️ Confirmer la Table'}
                </button>
              </form>
            </div>
          </div>
        )}
      </div>
    </>
  );
}
