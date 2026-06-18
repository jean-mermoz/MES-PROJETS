import { useSiteContent } from '../context/SiteContentContext';

const DEFAULTS = [
  { icon: '🌿', title: 'Ingrédients Frais du Jour',       desc: 'Produits locaux sélectionnés chaque matin : attiéké, plantain, poissons frais, épices authentiques' },
  { icon: '👨‍🍳', title: 'Chefs Ivoiriens & Camerounais', desc: 'Recettes transmises de génération en génération, revisitées avec élégance gastronomique'            },
  { icon: '🏨', title: 'Hôtel Boutique de Charme',         desc: "Chambres décorées avec soin, service personnalisé et confort 4 étoiles au cœur de l'Afrique"       },
];

export default function Trust() {
  const { trust } = useSiteContent();
  const items = trust?.items?.length ? trust.items : DEFAULTS;

  return (
    <div className="trust">
      <div className="trust-grid">
        {items.map((it, i) => (
          <div className="trust-item" key={i}>
            <div className="trust-icon">{it.icon}</div>
            <div className="trust-text">
              <h4>{it.title}</h4>
              <p>{it.desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
