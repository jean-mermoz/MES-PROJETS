const CONFIGS = {
  livraison: {
    icon: '🛵',
    title: 'Commande Envoyée ! 🛵',
    msg: 'Votre commande est enregistrée. Notre livreur vous contactera sous 30 minutes. Bon appétit !',
  },
  table: {
    icon: '✓',
    title: 'Table Réservée ! 🍽️',
    msg: 'Votre table à VILLA LTJ est confirmée. Un email de confirmation vous a été envoyé. À très bientôt !',
  },
  default: {
    icon: '✓',
    title: 'Chambre Réservée ! 🏨',
    msg: 'Votre chambre est réservée. Notre équipe vous contactera sous 2h pour finaliser votre séjour. Bienvenue à VILLA LTJ !',
  },
};

export default function Modal({ type, onClose }) {
  if (!type) return null;
  const { icon, title, msg } = CONFIGS[type] ?? CONFIGS.default;
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>✕</button>
        <div className="modal-check">{icon}</div>
        <h3>{title}</h3>
        <p>{msg}</p>
        <button className="btn btn-mustard" onClick={onClose}>Parfait, Merci !</button>
      </div>
    </div>
  );
}
