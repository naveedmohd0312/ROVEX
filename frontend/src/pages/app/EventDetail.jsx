import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, CalendarDays, Clock, ExternalLink, MapPin, Pencil, Trash2, Users, Video } from 'lucide-react';
import { eventsApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Async } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import { ConfirmModal } from '../../components/ui/Modal';
import { Avatar, Meta } from '../../components/ui/Misc';
import { fmtDate, fmtDateTime, fmtRange, isPast } from '../../lib/format';

export default function EventDetail() {
  const { id } = useParams();
  const { me, approvedClubs } = useAuth();
  const toast = useToast();
  const nav = useNavigate();
  const [busy, run] = useAction();
  const [del, setDel] = useState(false);

  const { data, loading, error, reload } = useFetch(async () => {
    const [event, mine] = await Promise.all([
      eventsApi.get(id),
      eventsApi.myRegistrations().catch(() => []),
    ]);
    const isOrganizer = approvedClubs.some((c) => c.id === event.organizer_verification);
    const registrations = isOrganizer ? await eventsApi.registrations(id).catch(() => []) : [];
    return { event, reg: mine.find((r) => r.event === Number(id)), registrations, isOrganizer };
  }, [id]);

  const act = (fn, ok) => run(async () => { try { await fn(); toast.success(ok); await reload(); } catch (e) { toast.error(errorMessage(e)); } });

  return (
    <Async loading={loading && !data} error={error} onRetry={reload}>
      {data && (() => {
        const { event: e, reg, registrations, isOrganizer } = data;
        const registered = reg?.status === 'registered';
        const closed = e.status !== 'upcoming' || isPast(e.registration_deadline);
        return (
          <div className="max-w-[860px]">
            <Link to="/events" className="inline-flex items-center gap-1.5 text-muted hover:text-ink text-[14px] mb-3"><ArrowLeft size={15} />Events</Link>
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 mb-6">
              <div className="min-w-0"><div className="mb-2"><Status value={e.status} /></div><h1 className="page-title break-words">{e.title}</h1><p className="text-muted mt-1.5">Organized by {e.club_name} · {e.organizer_username}</p></div>
              <div className="flex flex-wrap gap-2.5 shrink-0">
                {isOrganizer && <><Button icon={Pencil} to={`/events/${e.id}/edit`}>Edit</Button><Button variant="danger" icon={Trash2} onClick={() => setDel(true)}>Delete</Button></>}
                {!isOrganizer && (registered
                  ? <Button variant="danger" loading={busy} onClick={() => act(() => eventsApi.cancelRegistration(reg.id), 'Registration cancelled.')}>Cancel registration</Button>
                  : <Button variant="primary" disabled={closed} loading={busy} onClick={() => act(() => eventsApi.register(e.id), 'You are registered.')}>{closed ? 'Registration closed' : 'Register'}</Button>)}
              </div>
            </div>
            {reg && <p className="mb-5 flex items-center gap-2.5">Your registration: <Status value={reg.status} /></p>}
            <section className="card flex flex-col gap-3.5 mb-5">
              <Meta icon={CalendarDays}>{fmtRange(e.start_date, e.end_date)} · starts {fmtDateTime(e.start_date)}</Meta>
              <Meta icon={e.is_online ? Video : MapPin}>{e.is_online ? 'Online event' : e.location || 'Location to be announced'}</Meta>
              {e.is_online && e.online_url && (registered || isOrganizer) && <a href={e.online_url} target="_blank" rel="noreferrer" className="link inline-flex items-center gap-1.5 text-[14.5px]"><ExternalLink size={15} />Join link</a>}
              {e.registration_deadline && <Meta icon={Clock}>Register by {fmtDate(e.registration_deadline)}</Meta>}
            </section>
            <section className="card"><h2 className="font-bold text-[18px] mb-2">About this event</h2><p className="whitespace-pre-line text-[#e4e4e7]">{e.description}</p></section>
            {isOrganizer && (
              <section className="card mt-5"><h2 className="font-bold text-[18px] mb-3 inline-flex items-center gap-2"><Users size={18} />Registrations ({registrations.filter((r) => r.status === 'registered').length})</h2>
                {registrations.length === 0 ? <p className="text-muted">No one has registered yet.</p> : registrations.map((r) => (
                  <div key={r.id} className="flex items-center gap-3 py-2.5 border-t border-line first:border-0 first:pt-0"><Avatar name={r.username} /><p className="flex-1 font-medium">{r.username}</p><Status value={r.status} /></div>
                ))}
              </section>
            )}
            <ConfirmModal open={del} danger title="Delete this event?" text="Registered people will no longer see it. This cannot be undone." confirmLabel="Delete event" loading={busy} onClose={() => setDel(false)}
              onConfirm={() => run(async () => { try { await eventsApi.remove(e.id); toast.success('Event deleted.'); nav('/events', { replace: true }); } catch (er) { toast.error(errorMessage(er)); setDel(false); } })} />
          </div>
        );
      })()}
    </Async>
  );
}
