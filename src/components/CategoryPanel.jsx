import { useState } from 'react';

export default function CategoryPanel({ category, dishes, onClose, onAdd }) {
  const [added, setAdded] = useState({});

  const handleAdd = (dish) => {
    onAdd(dish);
    setAdded(p => ({ ...p, [dish.name]: true }));
    setTimeout(() => setAdded(p => ({ ...p, [dish.name]: false })), 1300);
  };

  return (
    <div className="cat-panel-overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="cat-panel">
        <div className="cat-panel-header">
          <div>
            <h2 className="cat-panel-title">{category}</h2>
            <p className="cat-panel-count">{dishes.length} plats disponibles</p>
          </div>
          <button className="cat-panel-close" onClick={onClose}>✕</button>
        </div>

        <div className="cat-dishes-grid">
          {dishes.map((dish, i) => (
            <div className="cat-dish-card" key={i}>
              <div className="cat-dish-img">
                <img src={dish.img} alt={dish.name} loading="lazy" />
                {dish.badge && <div className="cat-dish-badge">{dish.badge}</div>}
              </div>
              <div className="cat-dish-body">
                <div className="cat-dish-name">{dish.name}</div>
                <p className="cat-dish-desc">{dish.desc}</p>
                <div className="cat-dish-footer">
                  <div className="cat-dish-price">{dish.price}</div>
                  <button
                    className={`btn-add-cart${added[dish.name] ? ' added' : ''}`}
                    onClick={() => handleAdd(dish)}
                    title="Ajouter au panier"
                  >
                    {added[dish.name]
                      ? <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
                      : <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>
                    }
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
