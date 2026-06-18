import { useState, useRef, useMemo } from 'react';
import { menuData, categoriesData } from '../data/menuData';
import { useData } from '../context/DataContext';
import DishSlider    from './DishSlider';
import CategoryPanel from './CategoryPanel';
import Cart          from './Cart';

const TABS = [
  { key: 'entrees',  label: 'Entrées' },
  { key: 'plats',    label: 'Plats' },
  { key: 'desserts', label: 'Desserts' },
];

const CATS = [
  { label: 'Cuisine Ivoirienne',   sub: '6 plats', img: 'https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=400&q=80' },
  { label: 'Cuisine Camerounaise', sub: '6 plats', img: 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=400&q=80' },
  { label: 'Grillades',            sub: '5 plats', img: 'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=400&q=80' },
  { label: 'Desserts & Boissons',  sub: '6 choix', img: 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&q=80' },
];

const HEURES   = ['12:00','12:30','13:00','13:30','19:00','19:30','20:00','20:30','21:00','21:30'];
const COUVERTS = ['1 personne','2 personnes','3 personnes','4 personnes','5-6 personnes','7-10 personnes','10+ personnes'];

const GALLERY_PER_PAGE = 4;

export default function RestaurantView({ onSuccess }) {
  const { galleryData } = useData();
  const [tab,         setTab]         = useState('plats');
  const [selectedCat, setSelectedCat] = useState(null);
  const [cart,        setCart]        = useState([]);
  const [cartOpen,    setCartOpen]    = useState(false);
  const [toast,       setToast]       = useState(null);
  const [galleryPage, setGalleryPage] = useState(0);
  const toastTimer = useRef(null);

  const galleryTotalPages = Math.ceil(galleryData.length / GALLERY_PER_PAGE);
  const galleryVisible    = galleryData.slice(
    galleryPage * GALLERY_PER_PAGE,
    (galleryPage + 1) * GALLERY_PER_PAGE
  );

  const showToast = (dish) => {
    clearTimeout(toastTimer.current);
    setToast(dish);
    toastTimer.current = setTimeout(() => setToast(null), 2500);
  };

  const addToCart = (dish) => {
    setCart(prev => {
      const idx = prev.findIndex(it => it.name === dish.name);
      if (idx >= 0) {
        const next = [...prev];
        next[idx] = { ...next[idx], qty: next[idx].qty + 1 };
        return next;
      }
      return [...prev, { ...dish, qty: 1 }];
    });
    showToast(dish);
  };

  const updateQty  = (idx, qty) => setCart(prev => { const n = [...prev]; n[idx] = { ...n[idx], qty }; return n; });
  const removeItem = (idx)      => setCart(prev => prev.filter((_, i) => i !== idx));
  const totalItems = cart.reduce((s, it) => s + it.qty, 0);

  const tablesLeft = useMemo(() => Math.floor(Math.random() * 4) + 1, []);
  const submit = (e) => { e.preventDefault(); onSuccess('table'); e.target.reset(); };

  return (
    <>
      {/* ── 1. TABS + COVERFLOW ── */}
      <section className="menu-section" id="menu">
        <div className="container">
          <div className="section-header reveal" style={{ paddingTop: '72px' }}>
            <span className="section-label label-mustard">Notre Cuisine</span>
            <h2 className="section-title">Les Plats Incontournables</h2>
            <p className="section-sub">Cuisine ivoirienne et camerounaise sublimée par nos chefs</p>
            <div className="accent-line line-mustard" />
          </div>

          {/* TABS */}
          <div className="menu-tabs">
            {TABS.map(t => (
              <button
                key={t.key}
                className={`tab-btn${tab === t.key ? ' active' : ''}`}
                onClick={() => setTab(t.key)}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>

        {/* COVERFLOW */}
        <div className="container">
          <DishSlider key={tab} items={menuData[tab]} onAdd={addToCart} />
        </div>
      </section>

      {/* ── 2. TRUST ── */}
      <div className="trust">
        <div className="trust-grid">
          {[
            { icon: '🌿', title: 'Ingrédients du Jour',  desc: 'Produits frais sélectionnés chaque matin auprès de producteurs locaux' },
            { icon: '👨‍🍳', title: 'Chefs Experts',        desc: 'Recettes transmises de génération en génération' },
            { icon: '⭐', title: 'Note 4.9 / 5',          desc: 'Plus de 800 avis clients vérifiés' },
          ].map((it, i) => (
            <div className="trust-item" key={i}>
              <div className="trust-icon">{it.icon}</div>
              <div className="trust-text"><h4>{it.title}</h4><p>{it.desc}</p></div>
            </div>
          ))}
        </div>
      </div>

      {/* ── 3. CATÉGORIES CLIQUABLES ── */}
      <section className="categories-section">
        <div className="container">
          <div className="section-header reveal">
            <span className="section-label label-blue">Explorer par Catégorie</span>
            <h2 className="section-title">Choisissez votre Style</h2>
            <p className="section-sub">Cliquez pour voir tous les plats et composer votre commande</p>
            <div className="accent-line line-blue" />
          </div>
          <div className="categories-grid">
            {CATS.map((cat, i) => (
              <button key={i} className="cat-card cat-card-btn" onClick={() => setSelectedCat(cat.label)}>
                <img src={cat.img} alt={cat.label} loading="lazy" />
                <div className="cat-overlay">
                  <h3>{cat.label}</h3>
                  <span>{cat.sub}</span>
                  <div className="cat-explore-btn">Voir les plats →</div>
                </div>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* ── 4. GALERIE desktop ── */}
      <div className="gallery-strip">
        {galleryData.map((item, i) => (
          <img key={item.id ?? i} src={item.img} alt={item.alt || ''} loading="lazy" />
        ))}
      </div>

      {/* ── 4b. GALERIE mobile (carrousel 4 par page) ── */}
      <div className="gallery-mobile">
        <div className="gallery-mobile-grid">
          {galleryVisible.map((item, i) => (
            <img key={item.id ?? i} src={item.img} alt={item.alt || ''} loading="lazy" />
          ))}
          {/* Remplissage si moins de 4 images sur la page */}
          {Array.from({ length: Math.max(0, GALLERY_PER_PAGE - galleryVisible.length) }).map((_, i) => (
            <div key={`ph-${i}`} className="gallery-mobile-placeholder" />
          ))}
        </div>
        {galleryTotalPages > 1 && (
          <div className="gallery-mobile-nav">
            <button
              className="gallery-nav-btn"
              onClick={() => setGalleryPage(p => Math.max(0, p - 1))}
              disabled={galleryPage === 0}
              aria-label="Photos précédentes"
            >‹</button>
            <div className="gallery-nav-dots">
              {Array.from({ length: galleryTotalPages }).map((_, i) => (
                <span
                  key={i}
                  className={`gallery-nav-dot${i === galleryPage ? ' active' : ''}`}
                  onClick={() => setGalleryPage(i)}
                />
              ))}
            </div>
            <button
              className="gallery-nav-btn"
              onClick={() => setGalleryPage(p => Math.min(galleryTotalPages - 1, p + 1))}
              disabled={galleryPage === galleryTotalPages - 1}
              aria-label="Photos suivantes"
            >›</button>
          </div>
        )}
      </div>

      {/* ── 5. FORMULAIRE RÉSERVATION ── */}
      <section className="reservation-section" id="reservation">
        <div className="container">
          <div className="section-header reveal">
            <span className="section-label label-mustard">Réservation</span>
            <h2 className="section-title">Réserver votre Table</h2>
            <p className="section-sub">Confirmation sous 2h · Annulation gratuite 24h avant</p>
            <div className="urgency-badge">
              🔴 Plus que <strong>{tablesLeft} table{tablesLeft > 1 ? 's' : ''}</strong> disponible{tablesLeft > 1 ? 's' : ''} ce soir
            </div>
            <div className="accent-line line-mustard" />
          </div>
          <form className="res-form-solo" onSubmit={submit}>
            <div className="form-row">
              <div className="form-group"><label>Prénom</label><input type="text" placeholder="Votre prénom" required /></div>
              <div className="form-group"><label>Nom</label><input type="text" placeholder="Votre nom" required /></div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>Email</label><input type="email" placeholder="votre@email.com" required /></div>
              <div className="form-group"><label>Téléphone</label><input type="tel" placeholder="+225 07 XX XX XX XX" inputMode="tel" required onInput={e => { e.target.value = e.target.value.replace(/[^\d+\s()\-]/g, ''); }} /></div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>Date</label><input type="date" required min={new Date().toISOString().split('T')[0]} /></div>
              <div className="form-group">
                <label>Heure</label>
                <select required defaultValue=""><option value="" disabled>Sélectionner</option>{HEURES.map(h => <option key={h}>{h}</option>)}</select>
              </div>
            </div>
            <div className="form-group">
              <label>Nombre de couverts</label>
              <select required defaultValue=""><option value="" disabled>Sélectionner</option>{COUVERTS.map(c => <option key={c}>{c}</option>)}</select>
            </div>
            <div className="form-group">
              <textarea placeholder="Allergie alimentaire, occasion spéciale, demande particulière..." />
            </div>
            <button type="submit" className="btn btn-mustard btn-full res-submit">Confirmer ma Réservation</button>
          </form>
        </div>
      </section>

      {/* ── OVERLAYS ── */}
      {selectedCat && (
        <CategoryPanel
          category={selectedCat}
          dishes={categoriesData[selectedCat] || []}
          onClose={() => setSelectedCat(null)}
          onAdd={addToCart}
        />
      )}

      {totalItems > 0 && !cartOpen && (
        <div className="cart-fab-wrap">
          <div className="cart-fab-hint">
            <svg className="cart-fab-hint-arrow" viewBox="0 0 40 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M0 10 H32 M24 2 L38 10 L24 18" stroke="#27ae60" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>
          <button className="cart-fab" onClick={() => { setSelectedCat(null); setCartOpen(true); }} aria-label="Ouvrir le panier">
            🛒
            <span className="cart-fab-badge">{totalItems}</span>
          </button>
        </div>
      )}

      {cartOpen && (
        <Cart
          items={cart}
          onUpdateQty={updateQty}
          onRemove={removeItem}
          onClose={() => setCartOpen(false)}
          onSuccess={(orderType) => { setCart([]); onSuccess(orderType); }}
        />
      )}

      {toast && (
        <div className="cart-toast" key={toast.name}>
          <img src={toast.img} alt={toast.name} className="cart-toast-img" />
          <div className="cart-toast-body">
            <span className="cart-toast-check">✓</span>
            <div>
              <div className="cart-toast-title">Ajouté au panier</div>
              <div className="cart-toast-name">{toast.name}</div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
