import { createContext, useCallback, useContext, useState } from 'react';
import { CheckCircle2, AlertCircle, X } from 'lucide-react';

const ToastContext = createContext(null);
export const useToast = () => useContext(ToastContext);

export function ToastProvider({ children }) {
  const [items, setItems] = useState([]);
  const dismiss = useCallback((id) => setItems((s) => s.filter((t) => t.id !== id)), []);
  const push = useCallback((kind, text) => {
    const id = Math.random().toString(36).slice(2);
    setItems((s) => [...s, { id, kind, text }]);
    setTimeout(() => dismiss(id), kind === 'error' ? 6000 : 3500);
  }, [dismiss]);
  const api = { success: (t) => push('success', t), error: (t) => push('error', t) };
  return (
    <ToastContext.Provider value={api}>
      {children}
      <div className="fixed z-[100] bottom-24 md:bottom-6 right-4 left-4 sm:left-auto flex flex-col gap-2 sm:w-[380px]" aria-live="polite">
        {items.map((t) => (
          <div key={t.id} role={t.kind === 'error' ? 'alert' : 'status'}
            className={`flex items-start gap-3 rounded-xl border px-4 py-3 shadow-xl bg-card ${t.kind === 'error' ? 'border-[#5a2424]' : 'border-[#1f4d31]'}`}>
            {t.kind === 'error' ? <AlertCircle size={18} className="text-bad mt-0.5 shrink-0" /> : <CheckCircle2 size={18} className="text-ok mt-0.5 shrink-0" />}
            <p className="text-sm flex-1">{t.text}</p>
            <button onClick={() => dismiss(t.id)} aria-label="Dismiss" className="text-muted hover:text-ink"><X size={16} /></button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}
