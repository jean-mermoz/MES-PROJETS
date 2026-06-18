import { useEffect, useState } from 'react';
import { menuStore } from '../store';
import { menuData as staticMenu } from '../../data/menuData';
import AdminModal from '../components/AdminModal';
import ImageUpload from '../components/ImageUpload';
import { IconPlus, IconEdit, IconTrash, IconMenu } from '../icons';

const TABS = [
  { key: 'entrees', label: 'Entrées' },
  { key: 'plats', label: 'Plats' },
  { key: 'desserts', label: 'Desserts' },
];

const EMPTY = { name: '', desc: '', price: '', img: '', badge: '' };

export default function MenuAdmin() {
  const [data, setData] = useState({ entrees: [], plats: [], desserts: [] });
  const [active, setActive] = useState('entrees');
  const [editing, setEditing] = useState(null); // item being edited (or null)
  const [form, setForm] = useState(EMPTY);
  const [category, setCategory] = useState('entrees');

  const load = async () => setData(await menuStore.list(staticMenu));
  useEffect(() => { load(); }, []);

  const openNew = () => {
    setEditing({ isNew: true });
    setCategory(active);
    setForm(EMPTY);
  };
  const openEdit = (item) => {
    setEditing(item);
    setCategory(item.category || active);
    setForm({ name: item.name || '', desc: item.desc || '', price: item.price || '', img: item.img || '', badge: item.badge || '' });
  };

  const save = async () => {
    const payload = { ...form, badge: form.badge || null };
    if (editing?.isNew) {
      await menuStore.add(category, payload);
    } else {
      await menuStore.update(editing.id, category, payload);
    }
    setEditing(null);
    await load();
  };

  const remove = async (item) => {
    if (!window.confirm(`Supprimer « ${item.name} » ?`)) return;
    await menuStore.remove(item.id);
    await load();
  };

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));
  const list = data[active] || [];

  return (
    <>
      <div className="adm-toolbar">
        <div className="adm-tabs">
          {TABS.map((t) => (
            <button key={t.key} className={`adm-tab${active === t.key ? ' active' : ''}`} onClick={() => setActive(t.key)}>
              {t.label}
            </button>
          ))}
        </div>
        <button className="adm-btn adm-btn-primary" onClick={openNew}>
          <IconPlus /> Ajouter un plat
        </button>
      </div>

      <div className="adm-table-wrap">
        {list.length === 0 ? (
          <div className="adm-empty"><IconMenu /><p>Aucun plat dans cette catégorie.</p></div>
        ) : (
          <table className="adm-table">
            <thead>
              <tr>
                <th>Photo</th><th>Nom</th><th>Prix</th><th>Badge</th><th style={{ textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {list.map((item) => (
                <tr key={item.id}>
                  <td><img className="adm-table-thumb" src={item.img} alt={item.name} /></td>
                  <td>
                    <div className="adm-table-name">{item.name}</div>
                    <div className="adm-cell-muted">{item.desc?.slice(0, 60)}{item.desc?.length > 60 ? '…' : ''}</div>
                  </td>
                  <td>{item.price}</td>
                  <td>{item.badge ? <span className="adm-badge">{item.badge}</span> : <span className="adm-cell-muted">—</span>}</td>
                  <td>
                    <div className="adm-table-actions">
                      <button className="adm-btn-icon" onClick={() => openEdit(item)} title="Modifier"><IconEdit /></button>
                      <button className="adm-btn-icon danger" onClick={() => remove(item)} title="Supprimer"><IconTrash /></button>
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
          title={editing.isNew ? 'Nouveau plat' : 'Modifier le plat'}
          onClose={() => setEditing(null)}
          onSubmit={save}
        >
          <div className="adm-form-row">
            <div className="adm-form-group">
              <label>Nom *</label>
              <input value={form.name} onChange={(e) => set('name', e.target.value)} required />
            </div>
            <div className="adm-form-group">
              <label>Catégorie</label>
              <select value={category} onChange={(e) => setCategory(e.target.value)}>
                {TABS.map((t) => <option key={t.key} value={t.key}>{t.label}</option>)}
              </select>
            </div>
          </div>
          <div className="adm-form-group">
            <label>Description</label>
            <textarea value={form.desc} onChange={(e) => set('desc', e.target.value)} rows={3} />
          </div>
          <div className="adm-form-row">
            <div className="adm-form-group">
              <label>Prix</label>
              <input value={form.price} onChange={(e) => set('price', e.target.value)} placeholder="4 500 FCFA" />
            </div>
            <div className="adm-form-group">
              <label>Badge</label>
              <input value={form.badge} onChange={(e) => set('badge', e.target.value)} placeholder="Chef, Nouveau…" />
            </div>
          </div>
          <ImageUpload label="Photo" value={form.img} onChange={(v) => set('img', v)} />
        </AdminModal>
      )}
    </>
  );
}
