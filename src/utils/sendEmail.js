import emailjs from '@emailjs/browser';

const SERVICE  = import.meta.env.VITE_EMAILJS_SERVICE_ID;
const TPL_ADM  = import.meta.env.VITE_EMAILJS_TEMPLATE_ADMIN;
const TPL_CLI  = import.meta.env.VITE_EMAILJS_TEMPLATE_CLIENT;
const PUB_KEY  = import.meta.env.VITE_EMAILJS_PUBLIC_KEY;
const ADMIN_TO = 'jeanmermozgouraud@gmail.com';

/**
 * Envoie deux mails : notification admin + confirmation client (si email fourni).
 *
 * @param {Object} p
 * @param {string}   p.orderType      - ex: 'Commande livraison', 'Réservation table', 'Événement'
 * @param {string}   p.clientName
 * @param {string}   p.clientPhone
 * @param {string}   [p.clientEmail]  - mail client (optionnel)
 * @param {string}   [p.items]        - texte des articles
 * @param {string}   [p.total]        - montant formaté
 * @param {string}   [p.details]      - infos complémentaires (adresse, table, date...)
 * @param {string}   [p.notes]        - instructions / demandes spéciales
 */
export async function sendOrderEmail({
  orderType, clientName, clientPhone,
  clientEmail = '', items = '', total = '',
  details = '', notes = '',
}) {
  if (!SERVICE || !TPL_ADM || !PUB_KEY) return; // clés non configurées — silencieux

  const now = new Date().toLocaleString('fr-FR', { dateStyle: 'full', timeStyle: 'short' });

  const commonVars = {
    order_type:   orderType,
    client_name:  clientName,
    client_phone: clientPhone,
    client_email: clientEmail || '—',
    items,
    total,
    details,
    notes:        notes || '—',
    sent_at:      now,
  };

  // 1) Notification admin
  emailjs.send(SERVICE, TPL_ADM, { ...commonVars, to_email: ADMIN_TO }, PUB_KEY)
    .catch(() => {}); // silencieux — ne bloque pas l'UX

  // 2) Confirmation client (seulement si un email est fourni)
  if (clientEmail && TPL_CLI) {
    emailjs.send(SERVICE, TPL_CLI, { ...commonVars, to_email: clientEmail }, PUB_KEY)
      .catch(() => {});
  }
}
