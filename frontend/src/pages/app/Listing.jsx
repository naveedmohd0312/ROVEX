import { useState } from 'react';
import { Link } from 'react-router-dom';
import { CalendarDays, MapPin, Plus, Search, Trophy, Users, Video } from 'lucide-react';
import { eventsApi, hackathonsApi } from '../../api/services';
import { useDebounced, useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { Async, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import { Meta } from '../../components/ui/Misc';
import { fmtDate, fmtRange, isPast } from '../../lib/format';

const STATUSES = [['', 'Any status'], ['upcoming', 'Upcoming'], ['ongoing', 'Ongoing'], ['completed', 'Completed'], ['cancelled', 'Cancelled']];

export default function Listing({ kind }) {
  const isHack = kind === 'hackathon';
  const api = isHack ? hackathonsApi : eventsApi;
  const { isOrganizer } = useAuth();
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('upcoming');
  const q = useDebounced(search, 350);
  const { data, loading, error, reload } = useFetch(() => api.list({ search: q, status }), [kind, q, status], { initial: [] });
  const base = isHack ? '/hackathons' : '/events';
  const Icon = isHack ? Trophy : CalendarDays;

  return (
    <div>
      <PageHeader title={isHack ? 'Hackathons' : 'Events'} subtitle={isHack ? 'Form a team and build something in a weekend.' : 'Workshops, talks and meetups from verified clubs.'}
        actions={isOrganizer && <Button variant="primary" icon={Plus} to={`${base}/new`}>{isHack ? 'New hackathon' : 'New event'}</Button>} />
      <div className="flex flex-col sm:flex-row gap-3 mb-6">
        <label className="flex items-center gap-2.5 h-[44px] px-3.5 bg-card border border-line rounded-xl flex-1 focus-within:border-accent2">
          <Search size={17} className="text-muted" />
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder={isHack ? 'Search by title, theme or club' : 'Search by title or club'} aria-label="Search" className="bg-transparent outline-none flex-1 min-w-0" />
        </label>
        <select aria-label="Status" className="input sm:w-[180px]" value={status} onChange={(e) => setStatus(e.target.value)}>{STATUSES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
      </div>
      <Async loading={loading} error={error} onRetry={reload} empty={!data?.length}
        emptyProps={{ icon: Icon, title: `No ${isHack ? 'hackathons' : 'events'} found`, text: search || status ? 'Try another search or status.' : 'Nothing has been published yet.' }}>
        <div className="grid md:grid-cols-2 gap-4">
          {data.map((x) => (
            <Link key={x.id} to={`${base}/${x.id}`} className="card flex flex-col gap-3 hover:border-[#555] transition-colors">
              <div className="flex items-start justify-between gap-3"><h3 className="font-bold text-[20px] leading-[1.15]">{x.title}</h3><Status value={x.status} /></div>
              <p className="text-muted text-[14.5px] line-clamp-2">{x.description}</p>
              <div className="flex flex-wrap gap-x-4 gap-y-1.5 mt-auto">
                <Meta icon={CalendarDays}>{fmtRange(x.start_date, x.end_date)}</Meta>
                <Meta icon={x.is_online ? Video : MapPin}>{x.is_online ? 'Online' : x.location || 'Location to be announced'}</Meta>
                {isHack && <Meta icon={Users}>Teams of {x.min_team_size} to {x.max_team_size}</Meta>}
              </div>
              <p className="text-[13px] text-muted">By {x.club_name}{x.registration_deadline ? ` · ${isPast(x.registration_deadline) ? 'Registration closed' : `Register by ${fmtDate(x.registration_deadline)}`}` : ''}</p>
            </Link>
          ))}
        </div>
      </Async>
    </div>
  );
}
