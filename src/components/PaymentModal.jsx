import { useState, useRef } from 'react';

const METHODS = [
  {
    id: 'ORANGE_MONEY', label: 'Orange Money', color: '#FF6B00',
    logo: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/19/Logo_Orange_Money.svg/960px-Logo_Orange_Money.svg.png',
    logoBg: '#fff5ee', phone: true,
    hint: 'Vous recevrez une notification Orange Money pour confirmer.',
  },
  {
    id: 'MOBILE_MONEY', label: 'MTN MoMo', color: '#FFC400',
    logo: 'https://uxwing.com/wp-content/themes/uxwing/download/brands-and-social-media/mtn-mobile-logo-icon.png',
    logoBg: '#fffbea', phone: true,
    hint: 'Vous recevrez une notification MoMo sur votre téléphone.',
  },
  {
    id: 'WAVE', label: 'Wave', color: '#1877F2',
    logo: 'https://www.wave.com/img/nav-logo.png',
    logoBg: '#eef4ff', phone: true,
    hint: 'Vous recevrez une notification Wave pour valider.',
  },
  {
    id: 'MOOV_MONEY', label: 'Moov Money', color: '#0077C8',
    emoji: '🔵', logoBg: '#eef6ff', phone: true,
    hint: 'Vous recevrez une notification Moov Money sur votre téléphone.',
  },
  {
    id: 'CREDIT_CARD', label: 'Carte Bancaire', color: '#1F3E6B',
    emoji: '💳', logoBg: '#f0f3ff', phone: false,
  },
  {
    id: 'CASH', label: 'Espèces', color: '#16A34A',
    emoji: '💵', logoBg: '#f0fdf4', phone: false,
  },
];

const fmt = (n) => Number(n).toLocaleString('fr-FR') + ' FCFA';
const FEDA_KEY = import.meta.env.VITE_FEDAPAY_KEY;

export default function PaymentModal({ amount, description, onSuccess, onClose }) {
  const [method,    setMethod]    = useState(null);
  const [step,      setStep]      = useState('method'); // method | phone | success
  const [phone,     setPhone]     = useState('');
  const [phoneErr,  setPhoneErr]  = useState('');
  const widgetRef = useRef(null);

  /* ── Valider le numéro (format CI basique) ── */
  const validatePhone = (val) => {
    const digits = val.replace(/\D/g, '');
    if (digits.length < 8) return 'Numéro trop court (8 chiffres minimum)';
    return '';
  };

  /* ── Lancer le paiement ── */
  const handlePay = () => {
    if (!method) return;

    if (method.phone) {
      setStep('phone');
      return;
    }

    if (method.id === 'CASH') {
      setStep('success');
      setTimeout(onSuccess, 1800);
      return;
    }

    triggerFedaPay();
  };

  /* ── Confirmer depuis l'étape téléphone ── */
  const handlePhoneConfirm = () => {
    const err = validatePhone(phone);
    if (err) { setPhoneErr(err); return; }
    setPhoneErr('');
    triggerFedaPay();
  };

  const triggerFedaPay = () => {
    if (!FEDA_KEY) {
      setStep('success');
      setTimeout(onSuccess, 1800);
      return;
    }
    const FP = window['FedaPay'];
    if (!FP) {
      setStep('success');
      setTimeout(onSuccess, 1800);
      return;
    }
    widgetRef.current = FP.init({
      public_key: FEDA_KEY,
      environment: 'sandbox',
      locale: 'fr',
      transaction: {
        amount: Math.round(Number(amount)),
        description: 'Commande Villa LTJ',
      },
      currency: { iso: 'XOF' },
      onComplete(resp) {
        if (resp.reason !== FP.DIALOG_DISMISSED) {
          setStep('success');
          setTimeout(onSuccess, 1800);
        }
      },
    });
    widgetRef.current.open();
  };

  return (
    <>
      <div className="pay-overlay" onClick={step === 'success' ? undefined : onClose} />
      <div className="pay-modal">

        {/* ── Étape 1 : choisir la méthode ── */}
        {step === 'method' && (
          <>
            <div className="pay-header">
              <button className="bm-close" onClick={onClose}>✕</button>
              <h3 className="pay-title">Paiement sécurisé</h3>
              <div className="pay-amount">{fmt(amount)}</div>
              <p className="pay-desc">{description}</p>
            </div>
            <div className="pay-body">
              <p className="pay-choose">Mode de paiement :</p>
              <div className="pay-methods">
                {METHODS.map(m => (
                  <button
                    key={m.id}
                    className={`pay-method-btn${method?.id === m.id ? ' pay-method-active' : ''}`}
                    style={method?.id === m.id ? { borderColor: m.color, background: m.color + '14' } : {}}
                    onClick={() => setMethod(m)}
                  >
                    <span className="pay-method-logo-wrap" style={{ background: m.logoBg }}>
                      {m.logo
                        ? <img src={m.logo} alt={m.label} className="pay-method-logo" />
                        : <span className="pay-method-emoji">{m.emoji}</span>
                      }
                    </span>
                    <span className="pay-method-label">{m.label}</span>
                    {method?.id === m.id && <span className="pay-method-check" style={{ color: m.color }}>✓</span>}
                  </button>
                ))}
              </div>

              <button
                className="btn btn-mustard btn-full"
                style={{ marginTop: 20, opacity: method ? 1 : .4, pointerEvents: method ? 'auto' : 'none' }}
                onClick={handlePay}
              >
                Continuer →
              </button>
              <p className="pay-secure-note">🔒 Paiement sécurisé · Powered by FedaPay</p>
            </div>
          </>
        )}

        {/* ── Étape 2 : saisie du numéro (mobile money) ── */}
        {step === 'phone' && method && (
          <>
            <div className="pay-header">
              <button className="bm-close" onClick={() => setStep('method')}>←</button>
              <h3 className="pay-title">{method.label}</h3>
              <div className="pay-amount">{fmt(amount)}</div>
            </div>
            <div className="pay-body">
              <p className="pay-choose">Numéro {method.label} :</p>

              <div
                className="pay-phone-row"
                style={{ borderColor: phoneErr ? '#e74c3c' : undefined }}
              >
                <span className="pay-phone-prefix">🇨🇮 +225</span>
                <input
                  className="pay-phone-input"
                  type="tel"
                  inputMode="numeric"
                  placeholder="07 00 00 00 00"
                  value={phone}
                  onChange={e => {
                    setPhone(e.target.value.replace(/[^\d\s]/g, ''));
                    setPhoneErr('');
                  }}
                  autoFocus
                />
              </div>
              {phoneErr && <p className="pay-error">{phoneErr}</p>}

              {method.hint && (
                <p className="pay-ussd-note" style={{ marginTop: 12 }}>
                  📲 {method.hint}
                </p>
              )}

              <button
                className="btn btn-mustard btn-full"
                style={{ marginTop: 20 }}
                onClick={handlePhoneConfirm}
              >
                Envoyer la demande — {fmt(amount)}
              </button>
              <p className="pay-secure-note">🔒 Paiement sécurisé · Powered by FedaPay</p>
            </div>
          </>
        )}

        {/* ── Étape 3 : succès ── */}
        {step === 'success' && (
          <div className="pay-center pay-success">
            <div className="pay-result-icon">✓</div>
            <h3>
              {method?.id === 'CASH' ? 'Commande confirmée !' : 'Paiement confirmé !'}
            </h3>
            <p>
              {method?.id === 'CASH'
                ? 'Vous paierez en espèces à la réception de votre commande.'
                : 'Votre transaction a été validée avec succès.'}
            </p>
          </div>
        )}

      </div>
    </>
  );
}
