import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import { eventsApi, hackathonsApi } from '../../api/services';
import { errorMessage, fieldErrors } from '../../api/errors';
import { useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Checkbox, Input, Select, Textarea } from '../../components/ui/Field';
import Button from '../../components/ui/Button';
import { Async, Empty, PageHeader } from '../../components/ui/Feedback';
import { fromInputDateTime, toInputDateTime } from '../../lib/format';

/** One form for both events and hackathons (they share almost every field). */
export default function ScheduleForm({ kind }) {
  const isHack = kind === 'hackathon';
  const api = isHack ? hackathonsApi : eventsApi;
  const base = isHack ? '/hackathons' : '/events';
  const { id } = useParams();
  const editing = !!id;
  const { approvedClubs, isOrganizer } = useAuth();
  const toast = useToast();
  const nav = useNavigate();
  const [f, setF] = useState({
    organizer_verification: approvedClubs[0]?.id || '', title: '', description: '', theme: '', location: '', is_online: false, online_url: '',
    start_date: '', end_date: '', registration_deadline: '', min_team_size: 1, max_team_size: 4, status: 'upcoming',
  });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [busy, setBusy] = useState(false);

  const loaded = useFetch(async () => {
    const x = await api.get(id);
    setF((s) => ({ ...s, ...x, theme: x.theme || '', location: x.location || '', online_url: x.online_url || '',
      start_date: toInputDateTime(x.start_date), end_date: toInputDateTime(x.end_date), registration_deadline: toInputDateTime(x.registration_deadline) }));
    return x;
  }, [id], { enabled: editing });

  const set = (k) => (e) => { const v = e.target.type === 'checkbox' ? e.target.checked : e.target.value; setF((s) => ({ ...s, [k]: v })); setErrors((s) => ({ ...s, [k]: '' })); };

  if (!isOrganizer) {
    return (
      <Empty title="Only verified organizers can publish" text="Apply for organizer verification first. A platform admin reviews every request."
        action={<Button variant="primary" to="/organizer">Open organizer hub</Button>} />
    );
  }

  const validate = () => {
    const v = {};
    if (!f.title.trim()) v.title = 'Enter a title.';
    if (!f.description.trim()) v.description = 'Add a description.';
    if (!f.start_date) v.start_date = 'Choose a start date.';
    if (!f.end_date) v.end_date = 'Choose an end date.';
    if (f.start_date && f.end_date && new Date(f.end_date) < new Date(f.start_date)) v.end_date = 'The end must be after the start.';
    if (f.registration_deadline && f.start_date && new Date(f.registration_deadline) > new Date(f.start_date)) v.registration_deadline = 'Registration should close before it starts.';
    if (f.is_online && !f.online_url.trim()) v.online_url = 'Add the meeting link for an online session.';
    if (!f.is_online && !f.location.trim()) v.location = 'Add a location, or mark it as online.';
    if (isHack && Number(f.min_team_size) > Number(f.max_team_size)) v.max_team_size = 'Maximum cannot be smaller than minimum.';
    return v;
  };

  const submit = async (ev) => {
    ev.preventDefault();
    const v = validate(); setErrors(v); setFormError('');
    if (Object.keys(v).length) return;
    const payload = {
      title: f.title.trim(), description: f.description.trim(), location: f.is_online ? '' : f.location.trim(), is_online: f.is_online,
      online_url: f.is_online ? f.online_url.trim() : '', start_date: fromInputDateTime(f.start_date), end_date: fromInputDateTime(f.end_date),
      registration_deadline: fromInputDateTime(f.registration_deadline), status: f.status,
      ...(isHack ? { theme: f.theme.trim(), min_team_size: Number(f.min_team_size), max_team_size: Number(f.max_team_size) } : {}),
      ...(!editing ? { organizer_verification: Number(f.organizer_verification) } : {}),
    };
    setBusy(true);
    try {
      const saved = editing ? await api.update(id, payload) : await api.create(payload);
      toast.success(editing ? 'Saved.' : `${isHack ? 'Hackathon' : 'Event'} published.`);
      nav(`${base}/${saved.id || id}`);
    } catch (err) {
      const fe = fieldErrors(err); setErrors(fe);
      if (!Object.keys(fe).length || Object.keys(fe).some((k) => !(k in f))) setFormError(errorMessage(err));
    } finally { setBusy(false); }
  };

  return (
    <Async loading={editing && loaded.loading} error={editing ? loaded.error : ''} onRetry={loaded.reload}>
      <PageHeader title={editing ? `Edit ${isHack ? 'hackathon' : 'event'}` : `New ${isHack ? 'hackathon' : 'event'}`}
        back={<Link to={editing ? `${base}/${id}` : base} className="inline-flex items-center gap-1.5 text-muted hover:text-ink text-[14px] mb-3"><ArrowLeft size={15} />Back</Link>} />
      <form onSubmit={submit} noValidate className="flex flex-col gap-6 max-w-[760px]">
        {formError && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{formError}</p>}
        <section className="card flex flex-col gap-4">
          {!editing && (
            <Select label="Publishing as" value={f.organizer_verification} onChange={set('organizer_verification')} error={errors.organizer_verification}>
              {approvedClubs.map((c) => <option key={c.id} value={c.id}>{c.club_name}</option>)}
            </Select>
          )}
          <Input label="Title" value={f.title} onChange={set('title')} error={errors.title} />
          {isHack && <Input label="Theme" optional value={f.theme} onChange={set('theme')} error={errors.theme} />}
          <Textarea label="Description" rows={5} value={f.description} onChange={set('description')} error={errors.description} />
        </section>
        <section className="card flex flex-col gap-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <Input label="Starts" type="datetime-local" value={f.start_date} onChange={set('start_date')} error={errors.start_date} />
            <Input label="Ends" type="datetime-local" value={f.end_date} onChange={set('end_date')} error={errors.end_date} />
          </div>
          <Input label="Registration deadline" optional type="datetime-local" value={f.registration_deadline} onChange={set('registration_deadline')} error={errors.registration_deadline} />
          <Checkbox label="This is an online session" checked={f.is_online} onChange={set('is_online')} />
          {f.is_online ? <Input label="Meeting link" type="url" placeholder="https://" value={f.online_url} onChange={set('online_url')} error={errors.online_url} /> : <Input label="Location" value={f.location} onChange={set('location')} error={errors.location} />}
          {isHack && (
            <div className="grid sm:grid-cols-2 gap-4">
              <Input label="Minimum team size" type="number" min="1" value={f.min_team_size} onChange={set('min_team_size')} error={errors.min_team_size} />
              <Input label="Maximum team size" type="number" min="1" value={f.max_team_size} onChange={set('max_team_size')} error={errors.max_team_size} />
            </div>
          )}
          <Select label="Status" value={f.status} onChange={set('status')} error={errors.status}><option value="upcoming">Upcoming</option><option value="ongoing">Ongoing</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></Select>
        </section>
        <div className="flex gap-3"><Button variant="primary" type="submit" loading={busy}>{editing ? 'Save changes' : 'Publish'}</Button><Button to={editing ? `${base}/${id}` : base} disabled={busy}>Cancel</Button></div>
      </form>
    </Async>
  );
}
