import { useRef, useState } from 'react';
import { uploadFile } from '../uploadFile';

export default function ImageUpload({ value, onChange, accept = 'image/*', label = 'Photo' }) {
  const [loading, setLoading] = useState(false);
  const [drag,    setDrag]    = useState(false);
  const inputRef = useRef();

  const handle = async (file) => {
    if (!file) return;
    setLoading(true);
    try {
      const url = await uploadFile(file);
      onChange(url);
    } catch (e) {
      alert('Erreur lors du téléchargement : ' + e.message);
    } finally {
      setLoading(false);
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDrag(false);
    handle(e.dataTransfer.files[0]);
  };

  const isVideo = value && (value.startsWith('blob:') || /\.(mp4|webm|mov|avi)$/i.test(value));
  const hint    = accept === 'video/*' ? 'MP4, WebM, MOV' : 'JPG, PNG, WebP, GIF';

  return (
    <div className="adm-form-group">
      {label && <label>{label}</label>}

      <div
        className={`adm-upload-zone${drag ? ' drag' : ''}${loading ? ' uploading' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={onDrop}
        onClick={() => !loading && inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          style={{ display: 'none' }}
          onChange={(e) => handle(e.target.files[0])}
        />
        {loading ? (
          <span className="adm-upload-spinner">⏳ Téléchargement…</span>
        ) : (
          <>
            <span className="adm-upload-icon">📁</span>
            <span className="adm-upload-text">
              Glisser-déposer ou <u>cliquer pour parcourir</u>
            </span>
            <span className="adm-upload-hint">{hint}</span>
          </>
        )}
      </div>

      <div className="adm-upload-or">
        <span /><small>ou coller un lien</small><span />
      </div>

      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="https://…"
      />

      {value && !loading && (
        <div className="adm-upload-preview">
          {isVideo
            ? <video src={value} controls muted />
            : <img src={value} alt="aperçu" />}
        </div>
      )}
    </div>
  );
}
