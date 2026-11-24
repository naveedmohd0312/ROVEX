import { CheckCircle2, Clock, XCircle, Ban, CircleDot, Hourglass } from 'lucide-react';

// Status is always icon + text, never colour alone.
const MAP = {
  pending: { label: 'Pending', tone: 'pending', Icon: Clock },
  accepted: { label: 'Accepted', tone: 'ok', Icon: CheckCircle2 },
  approved: { label: 'Approved', tone: 'ok', Icon: CheckCircle2 },
  rejected: { label: 'Rejected', tone: 'bad', Icon: XCircle },
  registered: { label: 'Registered', tone: 'ok', Icon: CheckCircle2 },
  cancelled: { label: 'Cancelled', tone: 'bad', Icon: Ban },
  withdrawn: { label: 'Withdrawn', tone: 'neutral', Icon: Ban },
  expired: { label: 'Expired', tone: 'neutral', Icon: Hourglass },
  upcoming: { label: 'Upcoming', tone: 'pending', Icon: Clock },
  ongoing: { label: 'Ongoing', tone: 'ok', Icon: CircleDot },
  completed: { label: 'Completed', tone: 'neutral', Icon: CheckCircle2 },
  recruiting: { label: 'Recruiting', tone: 'ok', Icon: CircleDot },
  in_progress: { label: 'In progress', tone: 'pending', Icon: CircleDot },
  paused: { label: 'Paused', tone: 'neutral', Icon: Hourglass },
  team_full: { label: 'Team full', tone: 'neutral', Icon: CheckCircle2 },
};
const TONES = {
  pending: 'text-accent2 border-[#5a3515] bg-[#241709]',
  ok: 'text-ok border-[#1f4d31] bg-[#0f2118]',
  bad: 'text-bad border-[#5a2424] bg-[#241010]',
  neutral: 'text-[#d4d4d8] border-line bg-card2',
};

export default function Status({ value, label }) {
  const key = String(value || '').toLowerCase();
  const m = MAP[key] || { label: key ? key.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase()) : 'Unknown', tone: 'neutral', Icon: CircleDot };
  const { Icon } = m;
  return (
    <span className={`inline-flex items-center gap-1.5 h-[26px] px-2.5 rounded-lg text-[12.5px] font-semibold border whitespace-nowrap ${TONES[m.tone]}`}>
      <Icon size={14} />{label || m.label}
    </span>
  );
}
