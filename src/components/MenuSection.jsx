import { useState } from 'react';
import { useData } from '../context/DataContext';

const TABS = [
  { key: 'entrees', label: 'Entrées' },
  { key: 'plats',   label: 'Plats' },
  { key: 'desserts', label: 'Desserts' },
];

const CATS = [
  { label: 'Cuisine Ivoirienne', sub: '42 plats', img: 'https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=400&q=80' },
  { label: 'Cuisine Camerounaise', sub: '38 plats', img: 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=400&q=80' },
  { label: 'Grillades & Brochettes', sub: '24 plats', img: 'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=400&q=80' },
  { label: 'Desserts & Boissons', sub: '18 plats', img: 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&q=80' },
];

function MenuCard({ item }) {
  return (
    <div className="menu-card">
      <div className="menu-card-img">
        <img src={item.img} alt={item.name} loading="lazy" />
      </div>
      {item.badge && <div className="menu-badge">{item.badge}</div>}
      <div className="menu-card-body">
        <h3>{item.name}</h3>
        <p>{item.desc}</p>
        <div className="menu-card-footer">
          <span className="menu-price">{item.price}</span>
          <button className="add-btn" title="Commander">+</button>
        </div>
      </div>
    </div>
  );
}

export default function MenuSection() {
  const { menuData } = useData();
  const [active, setActive] = useState('entrees');

  return (
    <>
      {/* Featured dishes */}
      <section className="menu-section" id="menu">
        <div className="section-header">
          <span className="section-label label-mustard">Notre Cuisine</span>
          <h2 className="section-title title-dark">Les Plats Incontournables</h2>
          <p className="section-sub sub-dark">
            Voyage gustatif entre Abidjan et Yaoundé — cuisine ivoirienne et camerounaise sublimée par nos chefs
          </p>
          <div className="accent-line line-mustard" />
        </div>

        <div className="menu-tabs">
          {TABS.map(t => (
            <button
              key={t.key}
              className={`tab-btn${active === t.key ? ' active' : ''}`}
              onClick={() => setActive(t.key)}
            >
              {t.label}
            </button>
          ))}
        </div>

        <div className="menu-grid">
          {(menuData[active] || []).map((item, i) => <MenuCard key={i} item={item} />)}
        </div>
      </section>

      {/* Categories */}
      <section className="categories-section">
        <div className="section-header">
          <span className="section-label label-blue">Nos Gammes</span>
          <h2 className="section-title title-dark">Explorer par Catégorie</h2>
          <div className="accent-line line-blue" />
        </div>
        <div className="categories-grid">
          {CATS.map((cat, i) => (
            <div className="cat-card" key={i}>
              <img src={cat.img} alt={cat.label} loading="lazy" />
              <div className="cat-overlay">
                <h3>{cat.label}</h3>
                <span>{cat.sub}</span>
              </div>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}
