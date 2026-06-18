import { useEffect, useState } from 'react';
import { arrayStore } from '../store';
import { LS_KEYS } from '../../context/DataContext';
import { testimonialsData as staticTestimonials } from '../../data/staticData';
import AdminModal from '../components/AdminModal';
import { IconPlus, IconEdit, IconTrash, IconEye, IconEyeOff, IconStar } from '../icons';

const COL = 'testimonials';
const LS = LS_KEYS.testimonials;
const EMPTY = { name: '', origin: '', stars: 5, text: '', avatar: '', hidden: false };

function Stars({ n }) {
  return <span className="adm-stars">{'★'.repeat(n)}{'☆'.repeat(5 - n)}</span>;
}

export default function TestimonialsAdmin() {
  const [items, setItems] = useState([]);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY);

  const load = async () => setItems(await arrayStore.list(COL, LS, staticTestimonials));
  useEffect(() => { load(); }, []);

  const openNew = () => { setEditing({ isNew: true }); setForm(EMPTY); };
  const openEdit = (t) => {
    setEditing(t);
    setForm({ name: t.name || '', origin: t.origin || '', stars: t.stars || 5, text: t.text || '', avatar: t.avatar || '', hidden: !!t.hidden });
  };

  const save = async () => {
    const payload = { ...form, stars: Number(form.stars) };
    if (editing?.isNew) await arrayStore.add(COL, LS, staticTestimonials, payload);
    else await arrayStore.update(COL, LS, staticTestimonials, editing.id, payload);
    setEditing(null);
    await load();
  };

  const toggleHide = async (t) => {
    await arrayStore.update(COL, LS, staticTestimonials, t.id, { ...t, hidden: !t.hidden });
    await load();
  };

  const remove = async (t) => {
    if (!window.confirm(`Supprimer l'avis de « ${t.name} » ?`)) return;
    await arrayStore.remove(COL, LS, staticTestimonials, t.id);
    await load();
  };

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  return (
    <>
      <div className="adm-toolbar">
        <div />
        <button className="adm-btn adm-btn-primary" onClick={openNew}><IconPlus /> Ajouter un avis</button>
      </div>

      <div className="adm-table-wrap">
        {items.length === 0 ? (
          <div className="adm-empty"><IconStar /><p>Aucun avis.</p></div>
        ) : (
          <table className="adm-table">
            <thead>
              <tr><th>Note</th><th>Avis</th><th>Auteur</th><th>État</th><th style={{ textAlign: 'right' }}>Actions</th></tr>
            </thead>
            <tbody>
              {items.map((t) => (
                <tr key={t.id} style={{ opacity: t.hidden ? 0.55 : 1 }}>
                  <td><Stars n={t.stars} /></td>
                  <td><div className="adm-cell-muted" style={{ maxWidth: 360 }}>{t.text?.slice(0, 110)}{t.text?.length > 110 ? '…' : ''}</div></td>
                  <td>
                    <div className="adm-table-name">{t.name}</div>
                    <div className="adm-cell-muted">{t.origin}</div>
                  </td>
                  <td>{t.hidden ? <span className="adm-badge adm-badge-gray">Masqué</span> : <span className="adm-badge adm-badge-green">Visible</span>}</td>
                  <td>
                    <div className="adm-table-actions">
                      <button className="adm-btn-icon" onClick={() => toggleHide(t)} title={t.hidden ? 'Afficher' : 'Masquer'}>
                        {t.hidden ? <IconEye /> : <IconEyeOff />}
                      </button>
                      <button className="adm-btn-icon" onClick={() => openEdit(t)} title="Modifier"><IconEdit /></button>
                      <button className="adm-btn-icon danger" onClick={() => remove(t)} title="Supprimer"><IconTrash /></button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {editing && (
        <AdminModal
          title={editing.isNew ? 'Nouvel avis' : "Modifier l'avis"}
          onClose={() => setEditing(null)}
          onSubmit={save}
        >
          <div className="adm-form-row">
            <div className="adm-form-group">
              <label>Auteur *</label>
              <input value={form.name} onChange={(e) => set('name', e.target.value)} required />
            </div>
            <div className="adm-form-group">
              <label>Origine (ville / pays)</label>
              <input value={form.origin} onChange={(e) => set('origin', e.target.value)} placeholder="Abidjan, Côte d'Ivoire" />
            </div>
          </div>
          <div className="adm-form-group">
            <label>Note</label>
            <select value={form.stars} onChange={(e) => set('stars', Number(e.target.value))}>
              {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{'★'.repeat(n)} ({n})</option>)}
            </select>
          </div>
          <div className="adm-form-group">
            <label>Texte de l'avis</label>
            <textarea value={form.text} onChange={(e) => set('text', e.target.value)} rows={4} />
          </div>
          <div className="adm-form-group">
            <label>URL avatar</label>
            <input value={form.avatar} onChange={(e) => set('avatar', e.target.value)} placeholder="https://…" />
          </div>
        </AdminModal>
      )}
    </>
  );
}
