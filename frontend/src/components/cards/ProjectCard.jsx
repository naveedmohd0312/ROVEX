import { Link } from 'react-router-dom';
import { Sparkles } from 'lucide-react';
import Status from '../ui/Status';
import { Chips, SeatDots } from '../ui/Misc';

export default function ProjectCard({ p }) {
  return (
    <Link to={`/projects/${p.id}`} className="flex flex-col gap-3.5 bg-card border border-line rounded-[20px] p-6 min-h-[230px] hover:border-[#555] transition-colors">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-bold text-[20px] leading-[1.15] break-words">{p.project_name}</h3>
        <Status value={p.team_status === 'team_full' ? 'team_full' : p.status} />
      </div>
      <p className="text-muted text-[14.5px] line-clamp-3">{p.short_description}</p>
      <Chips items={(p.tech_stack || []).slice(0, 5)} />
      <div className="mt-auto flex flex-wrap items-center justify-between gap-x-3 gap-y-2">
        <SeatDots filled={p.current_members ?? 1} total={p.team_capacity ?? (p.members_needed || 0) + 1} />
        {p.beginner_friendly && <span className="inline-flex items-center gap-1.5 text-[12.5px] text-accent2 font-semibold"><Sparkles size={14} />Beginner friendly</span>}
      </div>
      <p className="text-[12.5px] text-muted -mt-1">by {p.owner}</p>
    </Link>
  );
}
