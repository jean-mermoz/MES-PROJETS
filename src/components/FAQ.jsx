import { useState } from 'react';

const FAQS = [
  {
    cat: 'Restaurant',
    items: [
      { q: 'Faut-il réserver à l\'avance ?', a: 'Nous recommandons fortement de réserver, surtout le week-end. Les réservations sont acceptées jusqu\'à 2h avant le service. Pour les groupes de 6+ personnes, la réservation est obligatoire.' },
      { q: 'Avez-vous des options végétariennes ou sans gluten ?', a: 'Oui, notre chef propose des alternatives végétariennes et sans gluten sur demande. Signalez vos allergies ou restrictions alimentaires lors de la réservation et nous adapterons votre menu.' },
      { q: 'Y a-t-il un dress code ?', a: 'Nous demandons une tenue correcte, ni trop formelle ni trop décontractée. Les tenues de plage ou de sport ne sont pas acceptées en soirée.' },
      { q: 'Acceptez-vous les paiements par carte ?', a: 'Oui, nous acceptons toutes les cartes bancaires, Orange Money, MTN Money et les espèces en FCFA.' },
    ],
  },
  {
    cat: 'Hôtel',
    items: [
      { q: 'Quels sont les horaires de check-in et check-out ?', a: 'Le check-in est disponible à partir de 14h00 et le check-out est à 12h00. Des arrivées tardives peuvent être arrangées sur demande préalable.' },
      { q: 'Le petit-déjeuner est-il inclus ?', a: 'Oui, le petit-déjeuner buffet ivoiro-camerounais est inclus dans tous nos forfaits. Il est servi de 7h00 à 10h30 dans notre salle à manger.' },
      { q: 'Y a-t-il un parking ?', a: 'Oui, un parking privé et sécurisé est disponible gratuitement pour tous nos clients hôtel. La capacité est de 30 véhicules.' },
      { q: 'Les animaux de compagnie sont-ils acceptés ?', a: 'Les animaux de compagnie ne sont malheureusement pas acceptés dans notre établissement pour préserver le confort de tous nos clients.' },
    ],
  },
  {
    cat: 'Événements',
    items: [
      { q: 'Quelle est la capacité maximale pour un événement ?', a: 'Notre salle principale peut accueillir jusqu\'à 200 personnes en configuration cocktail et 120 personnes en configuration dîner assis. Un espace extérieur est également disponible.' },
      { q: 'Proposez-vous des menus de groupe personnalisés ?', a: 'Absolument ! Notre chef crée des menus sur-mesure selon vos préférences, votre budget et les contraintes alimentaires de vos invités. Contactez-nous pour en discuter.' },
    ],
  },
];

export default function FAQ() {
  const [open, setOpen] = useState(null);

  const toggle = (id) => setOpen(open === id ? null : id);

  return (
    <section className="faq-section">
      <div className="container">
        <div className="section-header reveal">
          <span className="section-label label-blue">FAQ</span>
          <h2 className="section-title">Questions Fréquentes</h2>
          <p className="section-sub">Tout ce que vous devez savoir avant de venir</p>
          <div className="accent-line line-blue" />
        </div>

        <div className="faq-grid">
          {FAQS.map((group, gi) => (
            <div className="faq-group reveal" key={gi}>
              <div className="faq-group-title">{group.cat}</div>
              {group.items.map((item, ii) => {
                const id = `${gi}-${ii}`;
                const isOpen = open === id;
                return (
                  <div className={`faq-item${isOpen ? ' faq-open' : ''}`} key={ii}>
                    <button className="faq-q" onClick={() => toggle(id)}>
                      <span>{item.q}</span>
                      <span className="faq-icon">{isOpen ? '−' : '+'}</span>
                    </button>
                    {isOpen && <div className="faq-a">{item.a}</div>}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
