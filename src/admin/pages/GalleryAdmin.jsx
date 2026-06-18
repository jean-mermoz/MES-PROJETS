import { useEffect, useRef, useState } from 'react';
import { arrayStore } from '../store';
import { LS_KEYS, useData } from '../../context/DataContext';
import { galleryData as staticGallery } from '../../data/staticData';
import AdminModal from '../components/AdminModal';
import ImageUpload from '../components/ImageUpload';
import { uploadFile } from '../uploadFile';
import { IconPlus, IconTrash, IconImage } from '../icons';

const COL = 'gallery';
const LS  = LS_KEYS.gallery;
const EMPTY = { img: '', alt: '' };

export default function GalleryAdmin() {
  const { reloadGallery } = useData();
  const [items,    setItems]    = useState([]);
  const [editing,  setEditing]  = useState(null);
  const [form,     setForm]     = useState(EMPTY);
  const [progress, setProgress] = useState(null); // { done, total }
  const multiRef = useRef();

  const load = async () => {
    const data = await arrayStore.list(COL, LS, staticGallery);
    setItems(data);
    reloadGallery();
  };
  useEffect(() => { load(); }, []);

  /* ── Import multiple ── */
  const handleMulti = async (e) => {
    const files = Array.from(e.target.files);
    if (!files.length) return;
    e.target.value = '';

    setProgress({ done: 0, total: files.length });

    for (let i = 0; i < files.length; i++) {
      try {
        const url = await uploadFile(files[i]);
        await arrayStore.add(COL, LS, staticGallery, { img: url, alt: files[i].name.replace(/\.[^.]+$/, '') });
      } catch {
        /* ignore une image en erreur, continue les autres */
      }
      setProgress({ done: i + 1, total: files.length });
    }

    await load();
    setProgress(null);
  };

  /* ── Ajouter une seule photo ── */
  const save = async () => {
    await arrayStore.add(COL, LS, staticGallery, form);
    setEditing(null);
    await load();
  };

  const remove = async (item) => {
    if (!window.confirm('Supprimer cette photo ?')) return;
    await arrayStore.remove(COL, LS, staticGallery, item.id);
    await load();
  };

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  return (
    <>
      <div className="adm-toolbar">
        <div />
        <div style={{ display: 'flex', gap: 10 }}>
          {/* Import multiple */}
          <input
            ref={multiRef}
            type="file"
            accept="image/*"
            multiple
            style={{ display: 'none' }}
            onChange={handleMulti}
          />
          <button
            className="adm-btn adm-btn-secondary"
            onClick={() => multiRef.current?.click()}
            disabled={!!progress}
          >
            {progress
              ? `⏳ ${progress.done} / ${progress.total} en cours…`
              : '📁 Importer plusieurs photos'}
          </button>

          {/* Ajouter une seule */}
          <button className="adm-btn adm-btn-primary" onClick={() => { setForm(EMPTY); setEditing(true); }}>
            <IconPlus /> Ajouter une photo
          </button>
        </div>
      </div>

      {/* Barre de progression */}
      {progress && (
        <div className="adm-multi-progress">
          <div
            className="adm-multi-progress-bar"
            style={{ width: `${(progress.done / progress.total) * 100}%` }}
          />
          <span>{progress.done} / {progress.total} photo{progress.total > 1 ? 's' : ''} importée{progress.total > 1 ? 's' : ''}</span>
        </div>
      )}

      {items.length === 0 && !progress ? (
        <div className="adm-card">
          <div className="adm-empty">
            <IconImage />
            <p>Aucune photo dans la galerie.</p>
            <button className="adm-btn adm-btn-secondary" onClick={() => multiRef.current?.click()}>
              📁 Importer des photos
            </button>
          </div>
        </div>
      ) : (
        <div className="adm-gallery-grid">
          {items.map((item) => (
            <div className="adm-gallery-item" key={item.id}>
              <img src={item.img} alt={item.alt} />
              <div className="adm-gallery-item-bar">
                <span>{item.alt || 'Sans description'}</span>
                <button className="adm-btn-icon danger" onClick={() => remove(item)} title="Supprimer">
                  <IconTrash />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {editing && (
        <AdminModal title="Ajouter une photo" onClose={() => setEditing(null)} onSubmit={save} submitLabel="Ajouter">
          <ImageUpload label="Photo *" value={form.img} onChange={(v) => set('img', v)} />
          <div className="adm-form-group">
            <label>Texte alternatif (alt)</label>
            <input value={form.alt} onChange={(e) => set('alt', e.target.value)} placeholder="Description de l'image" />
          </div>
        </AdminModal>
      )}
    </>
  );
}
