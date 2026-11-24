import { useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Building2, Paperclip, Plus } from 'lucide-react';
import { organizerApi } from '../../api/services';
import { errorMessage, fieldErrors } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Async, Empty, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import Modal from '../../components/ui/Modal';
import { Input } from '../../components/ui/Field';
import { fmtDate } from '../../lib/format';

const MAX = 5 * 1024 * 1024;
const OK = ['application/pdf', 'image/png', 'image/jpeg'];

export default function OrganizerHub() {
  const { me, reloadClubs } = useAuth();
  const toast = useToast();
  const [open, setOpen] = useState(false);
  const [busy, run] = useAction();
  const fileRef = useRef(null);
  const [target, setTarget] = useState(null);
  const { data, loading, error, reload } = useFetch(() => organizerApi.myVerifications(), [], { initial: [] });

  if (me.account_type !== 'professional') {
    return <Empty icon={Building2} title="Organizer tools are for professional accounts" text="The backend only lets professional accounts apply to publish events and hackathons." />;
  }

  const pick = (v) => { setTarget(v); fileRef.current?.click(); };
  const onFile = (e) => {
    const file = e.target.files?.[0]; e.target.value = '';
    if (!file || !target) return;
    if (!OK.includes(file.type)) { toast.error('Upload a PDF, PNG or JPG file.'); return; }
    if (file.size > MAX) { toast.error('The file is larger than 5 MB.'); return; }
    run(async () => { try { await organizerApi.uploadDocument(target.id, file); toast.success('Document uploaded.'); await reload(); } catch (er) { toast.error(errorMessage(er)); } });
  };

  return (
    <div className="max-w-[820px]">
      <PageHeader title="Organizer hub" subtitle="Get verified as a club organizer to publish official events and hackathons." actions={<Button variant="primary" icon={Plus} onClick={() => setOpen(true)}>Apply for verification</Button>} />
      <input ref={fileRef} type="file" accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg" className="hidden" onChange={onFile} aria-label="Choose document" />
      <Async loading={loading && !data.length} error={error} onRetry={reload} empty={!data.length}
        emptyProps={{ icon: Building2, title: 'No verification requests yet', text: 'Tell us which club you organize and upload proof. A platform admin reviews it.', action: <Button variant="primary" onClick={() => setOpen(true)}>Apply for verification</Button> }}>
        <div className="flex flex-col gap-3.5">
          {data.map((v) => (
            <div key={v.id} className="card">
              <div className="flex items-start justify-between gap-3"><div><h3 className="font-bold text-[19px]">{v.club_name}</h3><p className="text-muted text-[13.5px]">Academic year {v.academic_year} · Submitted {fmtDate(v.submitted_at)}</p></div><Status value={v.status} /></div>
              {v.review_note && <p className="mt-3 text-[14px] bg-card2 rounded-xl px-3.5 py-2.5"><span className="text-muted">Admin note: </span>{v.review_note}</p>}
              {v.status === 'pending' && <div className="mt-4 flex flex-wrap items-center gap-3"><Button size="sm" icon={Paperclip} loading={busy && target?.id === v.id} onClick={() => pick(v)}>Upload supporting document</Button><span className="text-[12.5px] text-muted">PDF, PNG or JPG, up to 5 MB. An admin needs at least one document to approve.</span></div>}
              {v.status === 'approved' && <div className="mt-4 flex flex-wrap gap-2.5"><Button size="sm" variant="primary" to="/events/new">Publish an event</Button><Button size="sm" to="/hackathons/new">Publish a hackathon</Button></div>}
            </div>
          ))}
        </div>
      </Async>
      <ApplyModal open={open} onClose={() => setOpen(false)} onDone={async () => { setOpen(false); toast.success('Request submitted. Upload a document so it can be approved.'); await reload(); reloadClubs(); }} />
      <p className="text-[13px] text-muted mt-6">Not sure what counts as proof? A club letter, a faculty approval or an official page screenshot works. <Link to="/dashboard" className="link">Back to dashboard</Link></p>
    </div>
  );
}

function ApplyModal({ open, onClose, onDone }) {
  const [f, setF] = useState({ club_name: '', academic_year: '' });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [busy, setBusy] = useState(false);
  const submit = async () => {
    const v = {};
    if (!f.club_name.trim()) v.club_name = 'Enter the club name.';
    if (!f.academic_year.trim()) v.academic_year = 'Enter the academic year, for example 2026-27.';
    setErrors(v); setFormError('');
    if (Object.keys(v).length) return;
    setBusy(true);
    try { await organizerApi.apply({ club_name: f.club_name.trim(), academic_year: f.academic_year.trim() }); setF({ club_name: '', academic_year: '' }); onDone(); }
    catch (e) { const fe = fieldErrors(e); setErrors(fe); if (!Object.keys(fe).length) setFormError(errorMessage(e)); } finally { setBusy(false); }
  };
  return (
    <Modal open={open} onClose={onClose} title="Apply for organizer verification" footer={<><Button onClick={onClose} disabled={busy}>Cancel</Button><Button variant="primary" loading={busy} onClick={submit}>Submit request</Button></>}>
      <div className="flex flex-col gap-4">
        {formError && <p className="text-bad text-[14px]" role="alert">{formError}</p>}
        <Input label="Club or organization name" value={f.club_name} onChange={(e) => { setF({ ...f, club_name: e.target.value }); setErrors({ ...errors, club_name: '' }); }} error={errors.club_name} />
        <Input label="Academic year" placeholder="2026-27" value={f.academic_year} onChange={(e) => { setF({ ...f, academic_year: e.target.value }); setErrors({ ...errors, academic_year: '' }); }} error={errors.academic_year} />
      </div>
    </Modal>
  );
}
