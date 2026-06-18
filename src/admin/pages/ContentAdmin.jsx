import { useState } from 'react';
import { useSiteContent, useSiteContentUpdater } from '../../context/SiteContentContext';
import ImageUpload from '../components/ImageUpload';
import { IconEdit } from '../icons';

/* ─── helpers ─────────────────────────────────────────────── */
function setPath(obj, path, val) {
  const keys = path.split('.');
  let cur = obj;
  for (let i = 0; i < keys.length - 1; i++) {
    if (!cur[keys[i]] || typeof cur[keys[i]] !== 'object') cur[keys[i]] = {};
    cur = cur[keys[i]];
  }
  cur[keys[keys.length - 1]] = val;
  return obj;
}

function F({ label, value, onChange, textarea, type = 'text', hint, placeholder }) {
  return (
    <div className="adm-form-group">
      <label>{label}</label>
      {textarea
        ? <textarea value={value || ''} onChange={e => onChange(e.target.value)} rows={3} placeholder={placeholder} />
        : <input type={type} value={value || ''} onChange={e => onChange(e.target.value)} placeholder={placeholder} />}
      {hint && <div className="cn-hint">{hint}</div>}
    </div>
  );
}

function SBlock({ icon, title, sub, children, accent }) {
  return (
    <div className={`cn-block${accent ? ' cn-block-accent' : ''}`}>
      <div className="cn-block-header">
        {icon && <span className="cn-block-icon">{icon}</span>}
        <div>
          <div className="cn-block-title">{title}</div>
          {sub && <div className="cn-block-sub">{sub}</div>}
        </div>
      </div>
      <div className="cn-block-body">{children}</div>
    </div>
  );
}

/* ─── TABS ────────────────────────────────────────────────── */
const TABS = [
  { id: 'hero',       label: 'Accueil',           emoji: '🎬' },
  { id: 'trust',      label: 'Points forts',      emoji: '✅' },
  { id: 'stats',      label: 'Chiffres clés',     emoji: '📊' },
  { id: 'story',      label: 'Notre Histoire',    emoji: '📖' },
  { id: 'newsletter', label: 'Newsletter',        emoji: '📧' },
  { id: 'contact',    label: 'Contact',           emoji: '📍' },
  { id: 'footer',     label: 'Footer & Réseaux',  emoji: '🌐' },
];

/* ─── Hero ────────────────────────────────────────────────── */
function HeroTab({ draft, set }) {
  const cards = draft.hero?.cards || {};
  const CARD_LABELS = { restaurant: 'Restaurant', hotel: 'Hôtel', evenements: 'Événements', villa: 'La Villa' };

  return (
    <>
      <SBlock icon="🎬" title="Textes principaux" sub="Affichés en grand au centre de la page d'accueil">
        <div className="adm-form-row">
          <F label="Texte de bienvenue" value={draft.hero?.bienvenue} onChange={v => set('hero.bienvenue', v)} placeholder="Bienvenue à la Villa LTJ" />
          <F label="Sous-titre du logo" value={draft.hero?.logoSub} onChange={v => set('hero.logoSub', v)} />
        </div>
        <ImageUpload label="Vidéo de fond" value={draft.hero?.videoUrl || ''} onChange={v => set('hero.videoUrl', v)} accept="video/*" />
      </SBlock>

      <div className="cn-subheader">
        <span className="adm-badge" style={{ fontSize: 12, padding: '4px 12px' }}>4 cartes de navigation</span>
        <span className="cn-subheader-sub">Textes affichés dans chaque bouton de la page d'accueil</span>
      </div>

      <div className="cn-cards-grid">
        {Object.keys(CARD_LABELS).map(key => {
          const c = cards[key] || {};
          return (
            <div className="cn-hero-card" key={key}>
              <div className="cn-hero-card-label">{CARD_LABELS[key]}</div>
              <F label="Étiquette (tag)" value={c.tag} onChange={v => set(`hero.cards.${key}.tag`, v)} />
              <F label="Titre (2 lignes, séparées par \\n)" value={c.title} onChange={v => set(`hero.cards.${key}.title`, v)} />
              <F label="Sous-texte" value={c.sub} onChange={v => set(`hero.cards.${key}.sub`, v)} />
            </div>
          );
        })}
      </div>
    </>
  );
}

/* ─── Trust ───────────────────────────────────────────────── */
function TrustTab({ draft, setDraft }) {
  const items = draft.trust?.items || [];
  const upd = (i, field, val) => setDraft(d => {
    const next = (d.trust?.items || []).map((it, idx) => idx === i ? { ...it, [field]: val } : it);
    return { ...d, trust: { ...d.trust, items: next } };
  });

  return (
    <>
      <SBlock icon="✅" title="Bandeau de confiance" sub="3 arguments affichés juste sous la page d'accueil">
        <div className="cn-trust-grid">
          {items.map((it, i) => (
            <div className="cn-trust-item" key={i}>
              <div className="cn-trust-num">Point fort {i + 1}</div>
              <div className="adm-form-row">
                <F label="Icône (emoji)" value={it.icon} onChange={v => upd(i, 'icon', v)} placeholder="🌿" />
                <F label="Titre" value={it.title} onChange={v => upd(i, 'title', v)} />
              </div>
              <F label="Description" value={it.desc} onChange={v => upd(i, 'desc', v)} textarea placeholder="Description courte et percutante…" />
            </div>
          ))}
        </div>
      </SBlock>
    </>
  );
}

/* ─── Stats ───────────────────────────────────────────────── */
function StatsTab({ draft, set, setDraft }) {
  const items = draft.stats?.items || [];
  const upd = (i, field, val) => setDraft(d => {
    const next = (d.stats?.items || []).map((it, idx) => idx === i ? { ...it, [field]: val } : it);
    return { ...d, stats: { ...d.stats, items: next } };
  });

  return (
    <>
      <SBlock icon="📊" title="En-tête de la section" sub="Titre et description affichés au-dessus des chiffres">
        <div className="adm-form-row">
          <F label="Étiquette de section" value={draft.stats?.sectionLabel} onChange={v => set('stats.sectionLabel', v)} placeholder="Notre Histoire" />
          <F label="Titre principal" value={draft.stats?.title} onChange={v => set('stats.title', v)} />
        </div>
        <F label="Sous-titre / description" value={draft.stats?.subtitle} onChange={v => set('stats.subtitle', v)} textarea />
      </SBlock>

      <div className="cn-subheader">
        <span className="adm-badge" style={{ fontSize: 12, padding: '4px 12px' }}>4 statistiques animées</span>
      </div>

      <div className="cn-stats-grid">
        {items.map((s, i) => (
          <div className="cn-stat-item" key={i}>
            <div className="cn-stat-preview">
              <span className="cn-stat-preview-num">{s.target}{s.suffix}</span>
              <span className="cn-stat-preview-label">{s.label}</span>
            </div>
            <div className="cn-stat-fields">
              <div className="adm-form-row">
                <F label="Valeur" value={String(s.target)} onChange={v => upd(i, 'target', parseFloat(v) || 0)} type="number" />
                <F label="Suffixe (ex: +, ★)" value={s.suffix} onChange={v => upd(i, 'suffix', v)} placeholder="+" />
              </div>
              <div className="adm-form-row">
                <F label="Décimales" value={String(s.decimals)} onChange={v => upd(i, 'decimals', parseInt(v) || 0)} type="number" />
                <F label="Libellé" value={s.label} onChange={v => upd(i, 'label', v)} />
              </div>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

/* ─── Story ───────────────────────────────────────────────── */
function StoryTab({ draft, set, setDraft }) {
  const values = draft.story?.values || [];
  const updVal = (i, val) => setDraft(d => {
    const next = (d.story?.values || []).map((v, idx) => idx === i ? { ...v, label: val } : v);
    return { ...d, story: { ...d.story, values: next } };
  });

  return (
    <>
      <SBlock icon="📖" title="En-tête et identité" sub="Labels et années d'expérience affichés dans la section">
        <div className="adm-form-row">
          <F label="Étiquette" value={draft.story?.sectionLabel} onChange={v => set('story.sectionLabel', v)} placeholder="Notre Histoire" />
          <F label="Années d'expérience (badge photo)" value={draft.story?.experience} onChange={v => set('story.experience', v)} placeholder="15" />
        </div>
        <F label="Titre" value={draft.story?.title} onChange={v => set('story.title', v)} placeholder="L'Âme derrière chaque plat" />
      </SBlock>

      <SBlock icon="🖼️" title="Image de la section" sub="Photo affichée à gauche de l'histoire">
        <ImageUpload label="Photo" value={draft.story?.imageUrl || ''} onChange={v => set('story.imageUrl', v)} />
      </SBlock>

      <SBlock icon="📝" title="Texte de l'histoire" sub="Deux paragraphes affichés à droite de la photo">
        <F label="Paragraphe 1" value={draft.story?.paragraph1} onChange={v => set('story.paragraph1', v)} textarea />
        <F label="Paragraphe 2" value={draft.story?.paragraph2} onChange={v => set('story.paragraph2', v)} textarea />
      </SBlock>

      <SBlock icon="🏅" title="Valeurs" sub="3 points forts affichés sous les paragraphes">
        <div className="cn-values-list">
          {values.map((v, i) => (
            <div key={i} className="cn-value-row">
              <span className="cn-value-num">{i + 1}</span>
              <div className="adm-form-group" style={{ flex: 1, marginBottom: 0 }}>
                <input value={v.label} onChange={e => updVal(i, e.target.value)} placeholder={`Valeur ${i + 1}…`} />
              </div>
            </div>
          ))}
        </div>
      </SBlock>
    </>
  );
}

/* ─── Newsletter ──────────────────────────────────────────── */
function NewsletterTab({ draft, set }) {
  return (
    <SBlock icon="📧" title="Section Newsletter" sub="Bandeau d'inscription aux offres et événements">
      <div className="adm-form-row">
        <F label="Étiquette de section" value={draft.newsletter?.sectionLabel} onChange={v => set('newsletter.sectionLabel', v)} placeholder="Restez Connecté" />
        <F label="Texte du bouton" value={draft.newsletter?.buttonText} onChange={v => set('newsletter.buttonText', v)} placeholder="S'inscrire" />
      </div>
      <F label="Titre" value={draft.newsletter?.title} onChange={v => set('newsletter.title', v)} placeholder="Offres Exclusives & Événements" />
      <F label="Sous-titre" value={draft.newsletter?.subtitle} onChange={v => set('newsletter.subtitle', v)} textarea placeholder="Recevez nos menus du mois…" />
      <F label="Message après inscription" value={draft.newsletter?.successMsg} onChange={v => set('newsletter.successMsg', v)} placeholder="Merci ! Vous recevrez bientôt nos offres." />
    </SBlock>
  );
}

/* ─── Contact ─────────────────────────────────────────────── */
function ContactTab({ draft, set, setDraft }) {
  const hours = draft.contact?.hours || [];
  const updHour = (i, field, val) => setDraft(d => {
    const next = (d.contact?.hours || []).map((h, idx) => idx === i ? { ...h, [field]: val } : h);
    return { ...d, contact: { ...d.contact, hours: next } };
  });
  const delHour = (i) => setDraft(d => ({
    ...d, contact: { ...d.contact, hours: (d.contact?.hours || []).filter((_, idx) => idx !== i) }
  }));
  const addHour = () => setDraft(d => ({
    ...d, contact: { ...d.contact, hours: [...(d.contact?.hours || []), { day: '', time: '' }] }
  }));

  return (
    <>
      <SBlock icon="📞" title="Coordonnées" sub="Téléphone et email affichés partout sur le site">
        <div className="adm-form-row">
          <F label="Téléphone" value={draft.contact?.phone} onChange={v => set('contact.phone', v)} placeholder="+225 07 00 00 00 00" />
          <F label="Email" value={draft.contact?.email} onChange={v => set('contact.email', v)} type="email" placeholder="contact@villaltj.com" />
        </div>
      </SBlock>

      <SBlock icon="📍" title="Adresse & Carte" sub="Localisation affichée dans le footer et la section InfoBar">
        <F label="Adresse (Entrée = nouvelle ligne)" value={draft.contact?.address} onChange={v => set('contact.address', v)} textarea placeholder="Boulevard de la Corniche, Cocody&#10;Abidjan, Côte d'Ivoire" />
        <F label="Lien Google Maps (bouton « Voir sur Maps »)" value={draft.contact?.mapsUrl} onChange={v => set('contact.mapsUrl', v)} placeholder="https://maps.google.com/…" />
      </SBlock>

      <SBlock icon="🕐" title="Horaires d'ouverture" sub="Créneaux affichés dans la section InfoBar">
        <div className="cn-hours-list">
          {hours.map((h, i) => (
            <div className="cn-hour-row" key={i}>
              <div className="adm-form-group" style={{ flex: 1, marginBottom: 0 }}>
                <input value={h.day} onChange={e => updHour(i, 'day', e.target.value)} placeholder="Ex: Lundi – Vendredi" />
              </div>
              <div className="adm-form-group" style={{ flex: 1, marginBottom: 0 }}>
                <input value={h.time} onChange={e => updHour(i, 'time', e.target.value)} placeholder="Ex: 11h30 – 14h30 · 18h30 – 22h30" />
              </div>
              <button className="adm-btn-icon danger" type="button" onClick={() => delHour(i)} title="Supprimer">×</button>
            </div>
          ))}
        </div>
        <button className="adm-btn adm-btn-ghost adm-btn-sm" type="button" onClick={addHour} style={{ marginTop: 10 }}>
          + Ajouter un créneau
        </button>
      </SBlock>
    </>
  );
}

/* ─── Footer ──────────────────────────────────────────────── */
function FooterTab({ draft, set }) {
  const social = draft.footer?.social || {};
  const SOCIALS = [
    { key: 'instagram', label: 'Instagram', color: '#E1306C', icon: '📸' },
    { key: 'facebook',  label: 'Facebook',  color: '#1877F2', icon: '👍' },
    { key: 'tiktok',    label: 'TikTok',    color: '#000',    icon: '🎵' },
    { key: 'whatsapp',  label: 'WhatsApp',  color: '#25D366', icon: '💬' },
  ];

  return (
    <>
      <SBlock icon="📄" title="Textes du footer" sub="Description et copyright affichés en bas de toutes les pages">
        <F label="Description de la villa" value={draft.footer?.description} onChange={v => set('footer.description', v)} textarea placeholder="Un lieu d'exception où…" />
        <div className="adm-form-row">
          <F label="Années d'expérience (ex: 15)" value={draft.footer?.experience} onChange={v => set('footer.experience', v)} placeholder="15" />
          <F label="Texte copyright" value={draft.footer?.copyright} onChange={v => set('footer.copyright', v)} placeholder="© 2026 VILLA LTJ — Tous droits réservés" />
        </div>
        <F label="URL d'intégration de la carte (iframe)" value={draft.footer?.mapEmbedUrl} onChange={v => set('footer.mapEmbedUrl', v)} hint="Copiez le lien src depuis OpenStreetMap ou Google Maps > Partager > Intégrer" />
      </SBlock>

      <SBlock icon="🌐" title="Réseaux sociaux" sub="Liens vers vos pages — laissez vide pour désactiver le lien">
        <div className="cn-social-grid">
          {SOCIALS.map(({ key, label, color, icon }) => (
            <div className="cn-social-item" key={key} style={{ '--s-color': color }}>
              <div className="cn-social-header">
                <span className="cn-social-icon">{icon}</span>
                <span className="cn-social-label">{label}</span>
                {social[key] && <span className="adm-badge adm-badge-green" style={{ fontSize: 11 }}>Actif</span>}
              </div>
              <div className="adm-form-group" style={{ marginBottom: 0 }}>
                <input
                  value={social[key] || ''}
                  onChange={e => set(`footer.social.${key}`, e.target.value)}
                  placeholder={`https://${key}.com/villaltj`}
                />
              </div>
            </div>
          ))}
        </div>
      </SBlock>
    </>
  );
}

/* ─── Main ────────────────────────────────────────────────── */
export default function ContentAdmin() {
  const content       = useSiteContent();
  const updateContent = useSiteContentUpdater();
  const [tab,    setTab]    = useState('hero');
  const [draft,  setDraft]  = useState(() => JSON.parse(JSON.stringify(content)));
  const [saving, setSaving] = useState(false);
  const [saved,  setSaved]  = useState(false);

  const set = (path, val) => setDraft(d => setPath(structuredClone(d), path, val));

  const save = async () => {
    setSaving(true);
    await updateContent(draft);
    setSaving(false);
    setSaved(true);
    setTimeout(() => setSaved(false), 3500);
  };

  const reset = () => {
    if (!window.confirm('Annuler toutes les modifications non sauvegardées ?')) return;
    setDraft(JSON.parse(JSON.stringify(content)));
  };

  const tabProps = { draft, set, setDraft };

  return (
    <>
      {/* Toolbar */}
      <div className="adm-toolbar">
        <div className="adm-tabs">
          {TABS.map(t => (
            <button
              key={t.id}
              className={`adm-tab${tab === t.id ? ' active' : ''}`}
              onClick={() => setTab(t.id)}
            >
              <span className="cn-tab-emoji">{t.emoji}</span>
              {t.label}
            </button>
          ))}
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <button className="adm-btn adm-btn-ghost" onClick={reset}>Annuler</button>
          <button className="adm-btn adm-btn-primary" onClick={save} disabled={saving}>
            {saving ? '…' : saved ? '✓ Sauvegardé !' : 'Sauvegarder'}
          </button>
        </div>
      </div>

      {/* Notice */}
      <div className="adm-notice adm-notice-info" style={{ marginBottom: 20 }}>
        <strong>Aperçu instantané :</strong> après avoir cliqué <em>Sauvegarder</em>, ouvrez le site dans un autre onglet pour voir vos modifications.
      </div>

      {/* Content */}
      <div className="cn-content">
        {tab === 'hero'       && <HeroTab       {...tabProps} />}
        {tab === 'trust'      && <TrustTab      {...tabProps} />}
        {tab === 'stats'      && <StatsTab      {...tabProps} />}
        {tab === 'story'      && <StoryTab      {...tabProps} />}
        {tab === 'newsletter' && <NewsletterTab {...tabProps} />}
        {tab === 'contact'    && <ContactTab    {...tabProps} />}
        {tab === 'footer'     && <FooterTab     {...tabProps} />}
      </div>
    </>
  );
}
