import React, { useEffect, useId, useRef } from 'react';

/** Centred dialog on desktop, bottom sheet on phones. Uses the native <dialog> for focus handling. */
export default function Modal({ open, title, onClose, children }) {
  const ref = useRef(null);
  const titleId = useId();

  useEffect(() => {
    const dialog = ref.current;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      className="modal"
      aria-labelledby={titleId}
      onCancel={(e) => { e.preventDefault(); onClose(); }}
      onClick={(e) => e.target === ref.current && onClose()}
    >
      {open && (
        <div className="modal__body">
          <header className="modal__head">
            <h2 id={titleId}>{title}</h2>
            <button type="button" className="icon-button" onClick={onClose} aria-label="Close">×</button>
          </header>
          {children}
        </div>
      )}
    </dialog>
  );
}
