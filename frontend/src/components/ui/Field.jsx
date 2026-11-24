import { useId, useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';

export function Field({ label, hint, error, optional, children, htmlFor }) {
  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <label htmlFor={htmlFor} className="text-[13.5px] font-medium text-ink">
          {label}{optional && <span className="text-muted font-normal"> (optional)</span>}
        </label>
      )}
      {children}
      {error ? <p className="text-[13px] text-bad" role="alert">{error}</p> : hint ? <p className="text-[12.5px] text-muted">{hint}</p> : null}
    </div>
  );
}

export function Input({ label, hint, error, optional, className = '', ...rest }) {
  const id = useId();
  return (
    <Field label={label} hint={hint} error={error} optional={optional} htmlFor={id}>
      <input id={id} className={`input ${className}`} aria-invalid={!!error} {...rest} />
    </Field>
  );
}

export function PasswordInput({ label = 'Password', error, hint, ...rest }) {
  const id = useId();
  const [show, setShow] = useState(false);
  return (
    <Field label={label} error={error} hint={hint} htmlFor={id}>
      <div className="relative">
        <input id={id} type={show ? 'text' : 'password'} className="input pr-11" aria-invalid={!!error} {...rest} />
        <button type="button" onClick={() => setShow((s) => !s)} aria-label={show ? 'Hide password' : 'Show password'}
          className="absolute right-1.5 top-1/2 -translate-y-1/2 h-9 w-9 grid place-items-center text-muted hover:text-ink rounded-lg">
          {show ? <EyeOff size={18} /> : <Eye size={18} />}
        </button>
      </div>
    </Field>
  );
}

export function Textarea({ label, hint, error, optional, rows = 4, ...rest }) {
  const id = useId();
  return (
    <Field label={label} hint={hint} error={error} optional={optional} htmlFor={id}>
      <textarea id={id} rows={rows} className="input" aria-invalid={!!error} {...rest} />
    </Field>
  );
}

export function Select({ label, hint, error, optional, children, ...rest }) {
  const id = useId();
  return (
    <Field label={label} hint={hint} error={error} optional={optional} htmlFor={id}>
      <select id={id} className="input" aria-invalid={!!error} {...rest}>{children}</select>
    </Field>
  );
}

export function Checkbox({ label, hint, ...rest }) {
  const id = useId();
  return (
    <label htmlFor={id} className="flex items-start gap-3 cursor-pointer select-none">
      <input id={id} type="checkbox" className="mt-1 h-[18px] w-[18px] accent-[#FF7A18]" {...rest} />
      <span><span className="text-[14.5px] font-medium">{label}</span>{hint && <span className="block text-[12.5px] text-muted">{hint}</span>}</span>
    </label>
  );
}

/** Enter or comma adds a chip. Used for the project tech stack. */
export function ChipInput({ label, value, onChange, placeholder, error, hint }) {
  const id = useId();
  const [draft, setDraft] = useState('');
  const add = (raw) => {
    const t = raw.trim().replace(/,$/, '').trim();
    if (!t || value.some((v) => v.toLowerCase() === t.toLowerCase())) { setDraft(''); return; }
    onChange([...value, t]); setDraft('');
  };
  return (
    <Field label={label} error={error} hint={hint} htmlFor={id}>
      <div className="input !h-auto min-h-[44px] py-2 flex flex-wrap gap-1.5 items-center">
        {value.map((v) => (
          <span key={v} className="chip">{v}
            <button type="button" aria-label={`Remove ${v}`} onClick={() => onChange(value.filter((x) => x !== v))} className="text-muted hover:text-ink leading-none">×</button>
          </span>
        ))}
        <input id={id} value={draft} placeholder={value.length ? '' : placeholder}
          onChange={(e) => (e.target.value.endsWith(',') ? add(e.target.value) : setDraft(e.target.value))}
          onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); add(draft); } if (e.key === 'Backspace' && !draft && value.length) onChange(value.slice(0, -1)); }}
          onBlur={() => add(draft)}
          className="flex-1 min-w-[120px] bg-transparent outline-none text-ink placeholder:text-[#71717a]" />
      </div>
    </Field>
  );
}
