import { useEffect, useState } from 'react';
import { arrayStore } from '../store';
import { LS_KEYS } from '../../context/DataContext';
import { roomsData as staticRooms } from '../../data/menuData';
import AdminModal from '../components/AdminModal';
import ImageUpload from '../components/ImageUpload';
import { IconPlus, IconEdit, IconTrash, IconBed } from '../icons';

const COL = 'rooms';
const LS = LS_KEYS.rooms;
const EMPTY = { name: '', desc: '', price: '', tag: '', sub: '', img: '', amenities: [] };

export default function RoomsAdmin() {
  const [rooms, setRooms] = useState([]);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY);
  const [amenity, setAmenity] = useState('');

  const load = async () => setRooms(await arrayStore.list(COL, LS, staticRooms));
  useEffect(() => { load(); }, []);

  const openNew = () => { setEditing({ isNew: true }); setForm(EMPTY); };
  const openEdit = (r) => {
    setEditing(r);
    setForm({
      name: r.name || '', desc: r.desc || '', price: r.price || '',
      tag: r.tag || '', sub: r.sub || '', img: r.img || '',
      amenities: Array.isArray(r.amenities) ? [...r.amenities] : [],
    });
  };

  const save = async () => {
    if (editing?.isNew) await arrayStore.add(COL, LS, staticRooms, form);
    else await arrayStore.update(COL, LS, staticRooms, editing.id, form);
    setEditing(null);
    await load();
  };

  const remove = async (r) => {
    if (!window.confirm(`Supprimer « ${r.name} » ?`)) return;
    await arrayStore.remove(COL, LS, staticRooms, r.id);
    await load();
  };

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));
  const addAmenity = () => {
    const v = amenity.trim();
    if (!v) return;
    setForm((f) => ({ ...f, amenities: [...f.amenities, v] }));
    setAmenity('');
  };
  const removeAmenity = (i) => setForm((f) => ({ ...f, amenities: f.amenities.filter((_, j) => j !== i) }));

  return (
    <>
      <div className="adm-toolbar">
        <div />
        <button className="adm-btn adm-btn-primary" onClick={openNew}><IconPlus /> Ajouter une chambre</button>
      </div>

      <div className="adm-table-wrap">
        {rooms.length === 0 ? (
          <div className="adm-empty"><IconBed /><p>Aucune chambre.</p></div>
        ) : (
          <table className="adm-table">
            <thead>
              <tr><th>Photo</th><th>Nom</th><th>Prix</th><th>Tag</th><th style={{ textAlign: 'right' }}>Actions</th></tr>
            </thead>
            <tbody>
              {rooms.map((r) => (
                <tr key={r.id}>
                  <td><img className="adm-table-thumb" src={r.img} alt={r.name} /></td>
                  <td>
                    <div className="adm-table-name">{r.name}</div>
                    <div className="adm-cell-muted">{r.sub}</div>
                  </td>
                  <td>{r.price}</td>
                  <td>{r.tag ? <span className="adm-badge">{r.tag}</span> : '—'}</td>
                  <td>
                    <div className="adm-table-actions">
                      <button className="adm-btn-icon" onClick={() => openEdit(r)} title="Modifier"><IconEdit /></button>
                      <button className="adm-btn-icon danger" onClick={() => remove(r)} title="Supprimer"><IconTrash /></button>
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
          title={editing.isNew ? 'Nouvelle chambre' : 'Modifier la chambre'}
          onClose={() => setEditing(null)}
          onSubmit={save}
        >
          <div className="adm-form-group">
            <label>Nom *</label>
            <input value={form.name} onChange={(e) => set('name', e.target.value)} required />
          </div>
          <div className="adm-form-group">
            <label>Description</label>
            <textarea value={form.desc} onChange={(e) => set('desc', e.target.value)} rows={3} />
          </div>
          <div className="adm-form-row">
            <div className="adm-form-group">
              <label>Prix</label>
              <input value={form.price} onChange={(e) => set('price', e.target.value)} placeholder="75 000 FCFA" />
            </div>
            <div className="adm-form-group">
              <label>Tag</label>
              <input value={form.tag} onChange={(e) => set('tag', e.target.value)} placeholder="Disponible, Populaire…" />
            </div>
          </div>
          <div className="adm-form-group">
            <label>Sous-titre</label>
            <input value={form.sub} onChange={(e) => set('sub', e.target.value)} placeholder="par nuit · jusqu'à 2 personnes" />
          </div>
          <ImageUpload label="Photo" value={form.img} onChange={(v) => set('img', v)} />
          <div className="adm-form-group">
            <label>Équipements</label>
            <div className="adm-chip-add">
              <input
                value={amenity}
                onChange={(e) => setAmenity(e.target.value)}
                placeholder="Wi-Fi Premium…"
                onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); addAmenity(); } }}
              />
              <button type="button" className="adm-btn adm-btn-ghost" onClick={addAmenity}><IconPlus /></button>
            </div>
            <div className="adm-chips">
              {form.amenities.map((a, i) => (
                <span className="adm-chip" key={i}>{a}<button type="button" onClick={() => removeAmenity(i)}>×</button></span>
              ))}
            </div>
          </div>
        </AdminModal>
      )}
    </>
  );
}
