import { useEffect, useState } from 'react';
import { arrayStore } from '../store';
import { LS_KEYS } from '../../context/DataContext';
import { chefsData as staticChefs } from '../../data/staticData';
import AdminModal from '../components/AdminModal';
import ImageUpload from '../components/ImageUpload';
import { IconPlus, IconEdit, IconTrash, IconChef } from '../icons';

const COL = 'chefs';
const LS = LS_KEYS.chefs;
const EMPTY = { name: '', role: '', specialty: '', bio: '', img: '', flag: '' };

export default function ChefsAdmin() {
  const [chefs, setChefs] = useState([]);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY);

  const load = async () => setChefs(await arrayStore.list(COL, LS, staticChefs));
  useEffect(() => { load(); }, []);

  const openNew = () => { setEditing({ isNew: true }); setForm(EMPTY); };
  const openEdit = (c) => {
    setEditing(c);
    setForm({ name: c.name || '', role: c.role || '', specialty: c.specialty || '', bio: c.bio || '', img: c.img || '', flag: c.flag || '' });
  };

  const save = async () => {
    if (editing?.isNew) await arrayStore.add(COL, LS, staticChefs, form);
    else await arrayStore.update(COL, LS, staticChefs, editing.id, form);
    setEditing(null);
    await load();
  };

  const remove = async (c) => {
    if (!window.confirm(`Supprimer « ${c.name} » ?`)) return;
    await arrayStore.remove(COL, LS, staticChefs, c.id);
    await load();
  };

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  return (
    <>
      <div className="adm-toolbar">
        <div />
        <button className="adm-btn adm-btn-primary" onClick={openNew}><IconPlus /> Ajouter un chef</button>
      </div>

      {chefs.length === 0 ? (
        <div className="adm-card"><div className="adm-empty"><IconChef /><p>Aucun chef.</p></div></div>
      ) : (
        <div className="adm-grid">
          {chefs.map((c) => (
            <div className="adm-entity-card" key={c.id}>
              <img src={c.img} alt={c.name} />
              <div className="adm-entity-card-body">
                <div className="adm-entity-card-role">{c.role} {c.flag}</div>
                <h3>{c.name}</h3>
                <div className="adm-cell-muted" style={{ fontSize: 13 }}>{c.specialty}</div>
                <p className="adm-entity-card-text">{c.bio}</p>
              </div>
              <div className="adm-entity-card-actions">
                <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => openEdit(c)}><IconEdit /> Modifier</button>
                <button className="adm-btn adm-btn-danger adm-btn-sm" onClick={() => remove(c)}><IconTrash /></button>
              </div>
            </div>
          ))}
        </div>
      )}

      {editing && (
        <AdminModal
          title={editing.isNew ? 'Nouveau chef' : 'Modifier le chef'}
          onClose={() => setEditing(null)}
          onSubmit={save}
        >
          <div className="adm-form-row">
            <div className="adm-form-group">
              <label>Nom *</label>
              <input value={form.name} onChange={(e) => set('name', e.target.value)} required />
            </div>
            <div className="adm-form-group">
              <label>Drapeau (emoji)</label>
              <input value={form.flag} onChange={(e) => set('flag', e.target.value)} placeholder="🇨🇮" />
            </div>
          </div>
          <div className="adm-form-group">
            <label>Rôle</label>
            <input value={form.role} onChange={(e) => set('role', e.target.value)} placeholder="Chef Exécutif" />
          </div>
          <div className="adm-form-group">
            <label>Spécialité</label>
            <input value={form.specialty} onChange={(e) => set('specialty', e.target.value)} placeholder="Cuisine Ivoirienne Gastronomique" />
          </div>
          <div className="adm-form-group">
            <label>Biographie</label>
            <textarea value={form.bio} onChange={(e) => set('bio', e.target.value)} rows={3} />
          </div>
          <ImageUpload label="Photo" value={form.img} onChange={(v) => set('img', v)} />
        </AdminModal>
      )}
    </>
  );
}
