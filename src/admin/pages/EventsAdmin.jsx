import { useEffect, useState } from 'react';
import { arrayStore } from '../store';
import { LS_KEYS } from '../../context/DataContext';
import { eventsData as staticEvents } from '../../data/staticData';
import AdminModal from '../components/AdminModal';
import { IconPlus, IconEdit, IconTrash, IconEvent } from '../icons';

const COL = 'events';
const LS = LS_KEYS.events;
const EMPTY = { title: '', desc: '', cap: '', img: '' };

export default function EventsAdmin() {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY);

  const load = async () => setEvents(await arrayStore.list(COL, LS, staticEvents));
  useEffect(() => { load(); }, []);

  const openNew = () => { setEditing({ isNew: true }); setForm(EMPTY); };
  const openEdit = (ev) => {
    setEditing(ev);
    setForm({ title: ev.title || '', desc: ev.desc || '', cap: ev.cap || '', img: ev.img || '' });
  };

  const save = async () => {
    if (editing?.isNew) await arrayStore.add(COL, LS, staticEvents, form);
    else await arrayStore.update(COL, LS, staticEvents, editing.id, form);
    setEditing(null);
    await load();
  };

  const remove = async (ev) => {
    if (!window.confirm(`Supprimer « ${ev.title} » ?`)) return;
    await arrayStore.remove(COL, LS, staticEvents, ev.id);
    await load();
  };

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  return (
    <>
      <div className="adm-toolbar">
        <div />
        <button className="adm-btn adm-btn-primary" onClick={openNew}><IconPlus /> Ajouter un événement</button>
      </div>

      {events.length === 0 ? (
        <div className="adm-card"><div className="adm-empty"><IconEvent /><p>Aucun événement.</p></div></div>
      ) : (
        <div className="adm-grid">
          {events.map((ev) => (
            <div className="adm-entity-card" key={ev.id}>
              <img src={ev.img} alt={ev.title} />
              <div className="adm-entity-card-body">
                <h3>{ev.title}</h3>
                <div className="adm-entity-card-role">{ev.cap}</div>
                <p className="adm-entity-card-text">{ev.desc}</p>
              </div>
              <div className="adm-entity-card-actions">
                <button className="adm-btn adm-btn-ghost adm-btn-sm" onClick={() => openEdit(ev)}><IconEdit /> Modifier</button>
                <button className="adm-btn adm-btn-danger adm-btn-sm" onClick={() => remove(ev)}><IconTrash /></button>
              </div>
            </div>
          ))}
        </div>
      )}

      {editing && (
        <AdminModal
          title={editing.isNew ? 'Nouvel événement' : "Modifier l'événement"}
          onClose={() => setEditing(null)}
          onSubmit={save}
        >
          <div className="adm-form-group">
            <label>Titre *</label>
            <input value={form.title} onChange={(e) => set('title', e.target.value)} required />
          </div>
          <div className="adm-form-group">
            <label>Description</label>
            <textarea value={form.desc} onChange={(e) => set('desc', e.target.value)} rows={3} />
          </div>
          <div className="adm-form-group">
            <label>Capacité</label>
            <input value={form.cap} onChange={(e) => set('cap', e.target.value)} placeholder="Jusqu'à 200 invités" />
          </div>
          <div className="adm-form-group">
            <label>URL de la photo</label>
            <input value={form.img} onChange={(e) => set('img', e.target.value)} placeholder="https://…" />
            {form.img && <img className="adm-img-preview" src={form.img} alt="aperçu" />}
          </div>
        </AdminModal>
      )}
    </>
  );
}
