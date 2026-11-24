import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, BellRing, CheckCheck, Trash2 } from 'lucide-react';
import { notificationsApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useToast } from '../../context/ToastContext';
import { Async, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import { timeAgo } from '../../lib/format';

/** The backend stores paths like "/my-workspace/". Map them onto this app's routes. */
export function routeFor(url = '') {
  const path = url.replace(/\/+$/, '');
  if (!path) return null;
  if (path === '/my-workspace') return '/workspace';
  if (/^\/(projects|events|hackathons|workspace|calendar|profile|notifications)(\/\d+)?$/.test(path)) return path;
  return null;
}

const ping = () => window.dispatchEvent(new Event('rovex:notifications'));

export default function Notifications() {
  const nav = useNavigate();
  const toast = useToast();
  const [busy, run] = useAction();
  const [filter, setFilter] = useState('all');
  const { data, loading, error, reload, setData } = useFetch(() => notificationsApi.list(), [], { initial: [] });
  const unread = data.filter((n) => !n.is_read);
  const shown = filter === 'unread' ? unread : data;

  const markRead = async (n) => {
    if (n.is_read) return;
    setData((list) => list.map((x) => (x.id === n.id ? { ...x, is_read: true } : x)));
    try { await notificationsApi.markRead(n.id); ping(); } catch (e) { toast.error(errorMessage(e)); reload(); }
  };
  const open = async (n) => { await markRead(n); const to = routeFor(n.target_url); if (to) nav(to); };
  const remove = (n) => run(async () => { try { await notificationsApi.remove(n.id); setData((l) => l.filter((x) => x.id !== n.id)); ping(); } catch (e) { toast.error(errorMessage(e)); } });
  const markAll = () => run(async () => {
    try { await Promise.all(unread.map((n) => notificationsApi.markRead(n.id))); toast.success('All notifications marked as read.'); await reload(); ping(); } catch (e) { toast.error(errorMessage(e)); }
  });

  return (
    <div className="max-w-[760px]">
      <PageHeader title="Notifications" subtitle={unread.length ? `${unread.length} unread` : 'You are all caught up.'}
        actions={unread.length > 0 && <Button icon={CheckCheck} loading={busy} onClick={markAll}>Mark all as read</Button>} />
      <div className="flex gap-2 mb-4" role="group" aria-label="Filter">
        {[['all', 'All'], ['unread', 'Unread']].map(([v, l]) => <button key={v} aria-pressed={filter === v} onClick={() => setFilter(v)} className={`px-4 h-[34px] rounded-xl text-[13px] font-semibold border ${filter === v ? 'bg-accent border-accent text-[#111]' : 'border-line hover:bg-card2'}`}>{l}</button>)}
      </div>
      <Async loading={loading && !data.length} error={error} onRetry={reload} empty={!shown.length} emptyProps={{ icon: Bell, title: filter === 'unread' ? 'No unread notifications' : 'No notifications yet', text: 'Updates about your applications, teams and events show up here.' }}>
        <ul className="flex flex-col gap-2.5">
          {shown.map((n) => (
            <li key={n.id} className={`card !p-4 flex items-start gap-3.5 ${n.is_read ? '' : '!border-[#5a3515]'}`}>
              <span className={`mt-0.5 ${n.is_read ? 'text-muted' : 'text-accent'}`}>{n.is_read ? <Bell size={18} /> : <BellRing size={18} />}</span>
              <button onClick={() => open(n)} className="flex-1 min-w-0 text-left">
                <p className={n.is_read ? 'text-muted' : 'font-semibold'}>{n.title}{!n.is_read && <span className="sr-only"> (unread)</span>}</p>
                <p className="text-[14px] text-muted mt-0.5">{n.message}</p>
                <p className="text-[12.5px] text-muted mt-1.5">{n.actor_username ? `${n.actor_username} · ` : ''}{timeAgo(n.created_at)}</p>
              </button>
              <div className="flex gap-1 shrink-0">
                {!n.is_read && <button onClick={() => markRead(n)} aria-label="Mark as read" className="h-9 w-9 grid place-items-center rounded-lg text-muted hover:text-ink hover:bg-card2"><CheckCheck size={17} /></button>}
                <button onClick={() => remove(n)} aria-label="Delete notification" className="h-9 w-9 grid place-items-center rounded-lg text-muted hover:text-bad hover:bg-card2"><Trash2 size={17} /></button>
              </div>
            </li>
          ))}
        </ul>
      </Async>
    </div>
  );
}
