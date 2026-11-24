import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { CalendarDays, ChevronLeft, ChevronRight, Trophy } from 'lucide-react';
import { eventsApi, hackathonsApi } from '../../api/services';
import { useFetch } from '../../hooks/useFetch';
import { Async, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import { fmtDateTime } from '../../lib/format';

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const startOfDay = (d) => { const x = new Date(d); x.setHours(0, 0, 0, 0); return x; };
const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const mondayOf = (d) => { const x = startOfDay(d); x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); return x; };
const sameDay = (a, b) => a.toDateString() === b.toDateString();

export default function Calendar() {
  const [view, setView] = useState('month');
  const [cursor, setCursor] = useState(() => new Date());
  const [picked, setPicked] = useState(() => startOfDay(new Date()));
  const { data, loading, error, reload } = useFetch(async () => {
    const [e, h] = await Promise.all([eventsApi.list(), hackathonsApi.list()]);
    return [
      ...e.filter((x) => x.status !== 'cancelled').map((x) => ({ key: `e${x.id}`, kind: 'event', id: x.id, title: x.title, start: new Date(x.start_date), end: new Date(x.end_date), to: `/events/${x.id}`, raw: x })),
      ...h.filter((x) => x.status !== 'cancelled').map((x) => ({ key: `h${x.id}`, kind: 'hackathon', id: x.id, title: x.title, start: new Date(x.start_date), end: new Date(x.end_date), to: `/hackathons/${x.id}`, raw: x })),
    ];
  }, [], { initial: [] });

  const itemsOn = (day) => data.filter((i) => startOfDay(i.start) <= day && day <= startOfDay(i.end)).sort((a, b) => a.start - b.start);
  const days = useMemo(() => {
    if (view === 'week') { const m = mondayOf(cursor); return Array.from({ length: 7 }, (_, i) => addDays(m, i)); }
    const first = new Date(cursor.getFullYear(), cursor.getMonth(), 1);
    const m = mondayOf(first);
    return Array.from({ length: 42 }, (_, i) => addDays(m, i));
  }, [cursor, view]);

  const move = (dir) => setCursor((c) => (view === 'week' ? addDays(c, 7 * dir) : new Date(c.getFullYear(), c.getMonth() + dir, 1)));
  const title = view === 'week' ? `${days[0].toLocaleDateString(undefined, { day: 'numeric', month: 'short' })} to ${days[6].toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })}` : cursor.toLocaleDateString(undefined, { month: 'long', year: 'numeric' });
  const today = startOfDay(new Date());
  const pickedItems = itemsOn(picked);

  return (
    <div>
      <PageHeader title="Calendar" subtitle="Events and hackathons by date." />
      <div className="flex flex-wrap items-center gap-3 mb-4">
        <div className="flex items-center gap-1.5">
          <button aria-label="Previous" onClick={() => move(-1)} className="h-10 w-10 grid place-items-center rounded-xl border border-line hover:bg-card2"><ChevronLeft size={18} /></button>
          <button aria-label="Next" onClick={() => move(1)} className="h-10 w-10 grid place-items-center rounded-xl border border-line hover:bg-card2"><ChevronRight size={18} /></button>
        </div>
        <h2 className="font-display font-bold text-[20px] flex-1 min-w-[160px]">{title}</h2>
        <Button size="sm" onClick={() => { setCursor(new Date()); setPicked(today); }}>Today</Button>
        <div role="group" aria-label="Calendar view" className="flex border border-line rounded-xl overflow-hidden">
          {['month', 'week'].map((v) => <button key={v} aria-pressed={view === v} onClick={() => setView(v)} className={`px-4 h-[34px] text-[13px] font-semibold capitalize ${view === v ? 'bg-accent text-[#111]' : 'hover:bg-card2'}`}>{v}</button>)}
        </div>
      </div>
      <Async loading={loading && !data.length} error={error} onRetry={reload}>
        <div className="grid lg:grid-cols-[1fr_320px] gap-4">
          <section className="card !p-3 sm:!p-4">
            <div className="grid grid-cols-7 text-center text-[12px] text-muted mb-1.5">{DAYS.map((d) => <div key={d}>{d}</div>)}</div>
            <div className={`grid grid-cols-7 gap-px bg-line rounded-xl overflow-hidden border border-line`}>
              {days.map((d) => {
                const items = itemsOn(d);
                const dim = view === 'month' && d.getMonth() !== cursor.getMonth();
                const isPicked = sameDay(d, picked);
                return (
                  <button key={d.toISOString()} onClick={() => setPicked(d)} aria-label={`${d.toDateString()}, ${items.length} item${items.length === 1 ? '' : 's'}`} aria-pressed={isPicked}
                    className={`bg-card text-left p-1.5 sm:p-2 flex flex-col gap-1 ${view === 'week' ? 'min-h-[180px]' : 'min-h-[64px] sm:min-h-[96px]'} ${dim ? 'opacity-40' : ''} ${isPicked ? '!bg-card2 shadow-[inset_0_0_0_2px_#FF7A18]' : 'hover:bg-card2'}`}>
                    <span className={`text-[13px] font-semibold h-6 min-w-6 px-1 grid place-items-center rounded-full w-fit ${sameDay(d, today) ? 'bg-accent text-[#111]' : ''}`}>{d.getDate()}</span>
                    <span className="hidden sm:flex flex-col gap-0.5 w-full">
                      {items.slice(0, view === 'week' ? 8 : 2).map((i) => <span key={i.key} className={`truncate text-[11.5px] rounded px-1.5 py-0.5 ${i.kind === 'hackathon' ? 'bg-[#2a1a0c] text-accent2' : 'bg-[#26262b] text-[#d4d4d8]'}`}>{i.title}</span>)}
                      {items.length > (view === 'week' ? 8 : 2) && <span className="text-[11px] text-muted">+{items.length - (view === 'week' ? 8 : 2)} more</span>}
                    </span>
                    {items.length > 0 && <span className="sm:hidden flex gap-0.5">{items.slice(0, 3).map((i) => <span key={i.key} className="h-1.5 w-1.5 rounded-full bg-accent" />)}</span>}
                  </button>
                );
              })}
            </div>
            <p className="flex gap-4 text-[12.5px] text-muted mt-3"><span className="inline-flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded bg-[#26262b] border border-line" />Event</span><span className="inline-flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded bg-[#2a1a0c] border border-[#5a3515]" />Hackathon</span></p>
          </section>
          <aside className="card h-fit">
            <h3 className="font-bold text-[17px] mb-3">{picked.toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' })}</h3>
            {pickedItems.length === 0 ? <p className="text-muted text-[14.5px]">Nothing scheduled.</p> : pickedItems.map((i) => (
              <Link key={i.key} to={i.to} className="flex gap-3 py-3 border-t border-line first:border-0 first:pt-0 hover:text-accent2">
                {i.kind === 'hackathon' ? <Trophy size={18} className="text-accent mt-0.5 shrink-0" /> : <CalendarDays size={18} className="text-muted mt-0.5 shrink-0" />}
                <div className="min-w-0"><p className="font-medium">{i.title}</p><p className="text-muted text-[13px]">{fmtDateTime(i.start)}</p>{i.raw.club_name && <p className="text-muted text-[12.5px]">{i.raw.club_name}</p>}</div>
              </Link>
            ))}
            <p className="text-[12.5px] text-muted mt-4">Project deadlines are not shown because projects have no deadline field yet.</p>
          </aside>
        </div>
      </Async>
    </div>
  );
}
