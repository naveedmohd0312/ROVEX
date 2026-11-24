import { Plus } from 'lucide-react';
import { initials } from '../../lib/format';

export function Avatar({ name, size = 36, me }) {
  return (
    <span aria-hidden="true" style={{ width: size, height: size, fontSize: Math.round(size * 0.36) }}
      className={`grid place-items-center rounded-full border font-semibold shrink-0 ${me ? 'bg-[#2a1a0c] border-[#5a3515] text-accent2' : 'bg-card2 border-line text-ink'}`}>
      {initials(name)}
    </span>
  );
}

/** Filled dots = people already in, dashed dots = open seats. */
export function SeatDots({ filled, total }) {
  const t = Math.max(total, filled);
  return (
    <span className="inline-flex items-center gap-1.5 text-muted text-[13px] whitespace-nowrap" role="img" aria-label={`${filled} of ${t} seats filled`}>
      <span className="inline-flex gap-1">
        {Array.from({ length: Math.min(t, 8) }).map((_, i) => (
          <span key={i} className={`h-3.5 w-3.5 rounded-full ${i < filled ? 'bg-accent' : 'border-[1.5px] border-dashed border-[#777]'}`} />
        ))}
      </span>
      {Math.max(0, t - filled)} open
    </span>
  );
}

/** Big seat circles used in the orange hero. */
export function SeatRow({ names, openSeats }) {
  return (
    <div className="flex items-center flex-wrap gap-y-2" role="img" aria-label={`${names.length} members, ${openSeats} seats open`}>
      {names.slice(0, 5).map((n) => (
        <span key={n} className="h-12 w-12 rounded-full bg-[#111] text-accent2 grid place-items-center font-semibold text-[14px] -mr-1">{initials(n)}</span>
      ))}
      {Array.from({ length: Math.min(openSeats, 4) }).map((_, i) => (
        <span key={`o${i}`} className="h-12 w-12 rounded-full border-2 border-dashed border-[#111] text-[#111] grid place-items-center ml-2 first:ml-3"><Plus size={20} /></span>
      ))}
    </div>
  );
}

export function Tabs({ tabs, value, onChange }) {
  return (
    <div role="tablist" className="flex gap-1 overflow-x-auto border-b border-line mb-5 -mx-1 px-1">
      {tabs.map((t) => (
        <button key={t.value} role="tab" aria-selected={value === t.value} onClick={() => onChange(t.value)}
          className={`px-4 h-11 whitespace-nowrap font-medium text-[14.5px] border-b-2 -mb-px transition-colors ${value === t.value ? 'border-accent text-ink' : 'border-transparent text-muted hover:text-ink'}`}>
          {t.label}{t.count != null && <span className="ml-2 text-[12px] text-muted">{t.count}</span>}
        </button>
      ))}
    </div>
  );
}

export function Chips({ items = [] }) {
  if (!items.length) return null;
  return <div className="flex flex-wrap gap-1.5">{items.map((c) => <span key={c} className="chip">{c}</span>)}</div>;
}

export function Meta({ icon: Icon, children }) {
  return <span className="inline-flex items-center gap-1.5 text-muted text-[13.5px]">{Icon && <Icon size={15} />}{children}</span>;
}
