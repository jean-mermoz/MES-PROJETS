export default function AdminModal({ title, onClose, onSubmit, submitLabel = 'Enregistrer', children }) {
  return (
    <div className="adm-modal-overlay" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <form
        className="adm-modal"
        onSubmit={(e) => { e.preventDefault(); onSubmit(); }}
      >
        <div className="adm-modal-header">
          <h2>{title}</h2>
          <button type="button" className="adm-modal-close" onClick={onClose} aria-label="Fermer">×</button>
        </div>
        <div className="adm-modal-body">{children}</div>
        <div className="adm-modal-footer">
          <button type="button" className="adm-btn adm-btn-ghost" onClick={onClose}>Annuler</button>
          <button type="submit" className="adm-btn adm-btn-primary">{submitLabel}</button>
        </div>
      </form>
    </div>
  );
}
