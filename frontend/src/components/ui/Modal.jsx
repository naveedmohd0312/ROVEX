import { useEffect, useRef } from 'react';
import { X } from 'lucide-react';
import Button from './Button';

export default function Modal({ open, title, onClose, children, footer }) {
  const ref = useRef(null);
  useEffect(() => {
    if (!open) return undefined;
    const prev = document.activeElement;
    const onKey = (e) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', onKey);
    document.body.style.overflow = 'hidden';
    setTimeout(() => ref.current?.querySelector('input,textarea,select,button')?.focus(), 30);
    return () => { document.removeEventListener('keydown', onKey); document.body.style.overflow = ''; prev?.focus?.(); };
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-[90] grid place-items-end sm:place-items-center bg-black/70 p-0 sm:p-4" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div ref={ref} role="dialog" aria-modal="true" aria-label={title}
        className="w-full sm:max-w-[520px] max-h-[92vh] overflow-y-auto bg-card border border-line rounded-t-[24px] sm:rounded-[24px] p-6">
        <div className="flex items-start justify-between gap-4 mb-4">
          <h2 className="font-display font-bold text-xl">{title}</h2>
          <button onClick={onClose} aria-label="Close" className="text-muted hover:text-ink -mt-1 -mr-1 h-9 w-9 grid place-items-center"><X size={20} /></button>
        </div>
        {children}
        {footer && <div className="flex flex-wrap justify-end gap-2.5 mt-6">{footer}</div>}
      </div>
    </div>
  );
}

export function ConfirmModal({ open, title, text, confirmLabel = 'Confirm', danger, loading, onConfirm, onClose }) {
  return (
    <Modal open={open} title={title} onClose={onClose}
      footer={<><Button onClick={onClose} disabled={loading}>Cancel</Button><Button variant={danger ? 'danger' : 'primary'} loading={loading} onClick={onConfirm}>{confirmLabel}</Button></>}>
      <p className="text-muted">{text}</p>
    </Modal>
  );
}
