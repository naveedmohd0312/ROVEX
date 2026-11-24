import { useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import { organizerApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useToast } from '../../context/ToastContext';
import { Async, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import Modal from '../../components/ui/Modal';
import { Textarea } from '../../components/ui/Field';
import { Tabs } from '../../components/ui/Misc';
import { fmtDate } from '../../lib/format';

export default function AdminOrganizers() {
  const toast = useToast();
  const [tab, setTab] = useState('pending');
  const [review, setReview] = useState(null); // { item, decision }
  const [note, setNote] = useState('');
  const [busy, run] = useAction();
  const { data, loading, error, reload } = useFetch(() => organizerApi.adminList({ status: tab === 'all' ? '' : tab }), [tab], { initial: [] });

  const submit = () => run(async () => {
    try {
      await organizerApi.adminReview(review.item.id, { status: review.decision, review_note: note.trim() });
      toast.success(`Request ${review.decision}.`); setReview(null); setNote(''); await reload();
    } catch (e) { toast.error(errorMessage(e)); }
  });

  return (
    <div className="max-w-[860px]">
      <PageHeader title="Organizer approvals" subtitle="Staff only. Review club organizer verification requests." />
      <Tabs value={tab} onChange={setTab} tabs={[{ value: 'pending', label: 'Pending' }, { value: 'approved', label: 'Approved' }, { value: 'rejected', label: 'Rejected' }, { value: 'all', label: 'All' }]} />
      <Async loading={loading} error={error} onRetry={reload} empty={!data.length} emptyProps={{ icon: ShieldCheck, title: 'Nothing to review', text: 'No requests match this filter.' }}>
        <div className="flex flex-col gap-3.5">
          {data.map((v) => (
            <div key={v.id} className="card">
              <div className="flex items-start justify-between gap-3"><div><h3 className="font-bold text-[18px]">{v.club_name}</h3><p className="text-muted text-[13.5px]">By {v.organizer_username} · {v.academic_year} · {fmtDate(v.submitted_at)}</p></div><Status value={v.status} /></div>
              {v.review_note && <p className="text-[14px] mt-2 text-muted">Note: {v.review_note}</p>}
              {v.status === 'pending' && <div className="flex gap-2.5 mt-4"><Button size="sm" variant="primary" onClick={() => { setReview({ item: v, decision: 'approved' }); setNote(''); }}>Approve</Button><Button size="sm" variant="danger" onClick={() => { setReview({ item: v, decision: 'rejected' }); setNote(''); }}>Reject</Button></div>}
            </div>
          ))}
        </div>
      </Async>
      <p className="text-[13px] text-muted mt-5">Uploaded documents are not listed by the API yet, so they can only be opened in Django admin or the database. Approval fails if the request has no document.</p>
      <Modal open={!!review} onClose={() => setReview(null)} title={review ? `${review.decision === 'approved' ? 'Approve' : 'Reject'} ${review.item.club_name}` : ''}
        footer={<><Button onClick={() => setReview(null)} disabled={busy}>Cancel</Button><Button variant={review?.decision === 'approved' ? 'primary' : 'danger'} loading={busy} onClick={submit}>{review?.decision === 'approved' ? 'Approve' : 'Reject'}</Button></>}>
        <Textarea label="Note to the organizer" optional rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
      </Modal>
    </div>
  );
}
