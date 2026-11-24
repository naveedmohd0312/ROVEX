import { Link } from 'react-router-dom';

export function Mark({ size = 32, onAccent }) {
  return (
    <span style={{ width: size, height: size, fontSize: size * 0.6 }}
      className={`grid place-items-center rounded-[9px] font-display font-bold shrink-0 ${onAccent ? 'bg-[#111] text-accent' : 'bg-accent text-[#111]'}`}>R</span>
  );
}

export default function Logo({ to = '/', size, onAccent }) {
  return (
    <Link to={to} className="inline-flex items-center gap-2.5 font-display font-bold text-xl tracking-wide" aria-label="ROVEX home">
      <Mark size={size} onAccent={onAccent} />ROVEX
    </Link>
  );
}
