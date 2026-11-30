import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Check, X } from 'lucide-react';
import { eventsApi, hackathonsApi, projectsApi, teamsApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Async, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import { Avatar, Tabs } from '../../components/ui/Misc';
import { fmtDate, timeAgo } from '../../lib/format';

function Row({ to, title, meta, right, avatar }) {
  const inner = (<>
    {avatar && <Avatar name={avatar} />}
    <div className="flex-1 min-w-0"><p className="font-medium truncate">{title}</p>{meta && <p className="text-muted text-[13px] truncate">{meta}</p>}</div>
    {right}
  </>);
  const cls = 'flex items-center gap-3 py-3 border-t border-line first:border-0 first:pt-0';
  return to ? <Link to={to} className={cls}>{inner}</Link> : <div className={cls}>{inner}</div>;
}

const none = (t) => <p className="text-muted">{t}</p>;

export default function Workspace() {
  const { me } = useAuth();
  const toast = useToast();
  const [tab, setTab] = useState('projects');
  const [busy, run] = useAction();

  const { data, loading, error, reload } = useFetch(async () => {
    const [projects, myApps, teams, eventRegs, hackRegs, myReqs, hacks, eventsList] = await Promise.all([
      projectsApi.list(), projectsApi.myApplications(), teamsApi.mine(), eventsApi.myRegistrations(), hackathonsApi.myRegistrations(),
      hackathonsApi.myJoinRequests(), hackathonsApi.list(), eventsApi.list().catch(() => []),
    ]);
    const owned = projects.filter((p) => p.owner === me.username);
    const incoming = (await Promise.all(owned.map((p) => projectsApi.applications(p.id).catch(() => [])))).flat();
    // Hackathon teams I created, so I can review their join requests.
    const live = hacks.filter((h) => h.status === 'upcoming' || h.status === 'ongoing').slice(0, 6);
    const hackTeams = (await Promise.all(live.map((h) => hackathonsApi.teams(h.id).then((t) => t.map((x) => ({ ...x, hackathon_title: h.title }))).catch(() => [])))).flat();
    const myTeams = hackTeams.filter((t) => t.members.some((m) => m.user === me.id));
    const teamIncoming = (await Promise.all(myTeams.filter((t) => t.created_by === me.id).map((t) => hackathonsApi.teamJoinRequests(t.id).then((r) => r.map((x) => ({ ...x, team_name: t.team_name, hackathon: t.hackathon, hackathon_title: t.hackathon_title }))).catch(() => [])))).flat();
    const eventTitles = Object.fromEntries(eventsList.map((e) => [e.id, e.title]));
    const hackTitles = Object.fromEntries(hacks.map((h) => [h.id, h.title]));
    return { owned, joined: teams.filter((t) => !owned.some((p) => p.id === t.project) && t.members.some((m) => m.user === me.id)), myApps, incoming, hackTeams: myTeams, myReqs, teamIncoming, eventRegs, hackRegs, eventTitles, hackTitles, projectTeams: teams };
  }, []);

  const act = (fn, ok) => run(async () => { try { await fn(); toast.success(ok); await reload(); } catch (e) { toast.error(errorMessage(e)); } });

  return (
    <div>
      <PageHeader title="My Workspace" subtitle="Everything you are part of, and everything waiting on you." />
      <Async loading={loading && !data} error={error} onRetry={reload}>
        {data && (() => {
          const pendingIncoming = data.incoming.filter((a) => a.status === 'pending');
          const pendingReqs = data.teamIncoming.filter((r) => r.status === 'pending');
          const tabs = [
            { value: 'projects', label: 'Projects', count: data.owned.length + data.joined.length },
            { value: 'applications', label: 'My applications', count: data.myApps.length },
            { value: 'incoming', label: 'Incoming applications', count: pendingIncoming.length || undefined },
            { value: 'teams', label: 'Teams', count: data.projectTeams.length + data.hackTeams.length },
            { value: 'requests', label: 'Join requests', count: (pendingReqs.length + data.myReqs.length) || undefined },
            { value: 'registrations', label: 'Registrations', count: data.eventRegs.length + data.hackRegs.length },
          ];
          return (
            <>
              <Tabs tabs={tabs} value={tab} onChange={setTab} />
              <section className="card">
                {tab === 'projects' && (<>
                  <h2 className="font-bold text-[17px] mb-3">Created by you</h2>
                  {data.owned.length === 0 ? none('You have not created a project.') : data.owned.map((p) => <Row key={p.id} to={`/projects/${p.id}`} title={p.project_name} meta={`${p.current_members} of ${p.team_capacity} seats filled`} right={<Status value={p.status} />} />)}
                  <h2 className="font-bold text-[17px] mt-6 mb-3">Joined</h2>
                  {data.joined.length === 0 ? none('You have not joined another project yet.') : data.joined.map((t) => <Row key={t.id} to={`/projects/${t.project}`} title={t.project_name} meta={`${t.members.length} members`} right={<Status value="accepted" label="Member" />} />)}
                </>)}

                {tab === 'applications' && (data.myApps.length === 0 ? none('You have not applied to a project yet.') : data.myApps.map((a) => <Row key={a.id} to={`/projects/${a.project}`} title={a.project_name} meta={`${a.role} · ${timeAgo(a.created_at)}`} right={<Status value={a.status} />} />))}

                {tab === 'incoming' && (data.incoming.length === 0 ? none('No one has applied to your projects yet.') : data.incoming.map((a) => (
                  <Row key={a.id} avatar={a.applicant} title={`${a.applicant} applied as ${a.role}`} meta={`${a.project_name}${a.message ? ` · ${a.message}` : ''}`}
                    right={a.status === 'pending' ? <div className="flex gap-2"><Button size="sm" variant="primary" icon={Check} disabled={busy} onClick={() => act(() => projectsApi.setApplicationStatus(a.id, 'accepted'), 'Application accepted.')}>Accept</Button><Button size="sm" icon={X} disabled={busy} onClick={() => act(() => projectsApi.setApplicationStatus(a.id, 'rejected'), 'Application rejected.')}>Reject</Button></div> : <Status value={a.status} />} />
                )))}

                {tab === 'teams' && (<>
                  <h2 className="font-bold text-[17px] mb-3">Project teams</h2>
                  {data.projectTeams.length === 0 ? none('You are not on a project team yet.') : data.projectTeams.map((t) => <Row key={t.id} to={`/projects/${t.project}`} title={t.project_name} meta={t.members.map((m) => m.username).join(', ')} />)}
                  <h2 className="font-bold text-[17px] mt-6 mb-3">Hackathon teams</h2>
                  {data.hackTeams.length === 0 ? none('You are not on a hackathon team.') : data.hackTeams.map((t) => <Row key={t.id} to={`/hackathons/${t.hackathon}`} title={t.team_name} meta={`${t.hackathon_title} · ${t.members.length} members`} right={t.created_by === me.id ? <Status value="accepted" label="Creator" /> : null} />)}
                </>)}

                {tab === 'requests' && (<>
                  <h2 className="font-bold text-[17px] mb-3">Requests to your hackathon teams</h2>
                  {data.teamIncoming.length === 0 ? none('No one has asked to join your teams.') : data.teamIncoming.map((r) => (
                    <Row key={r.id} avatar={r.applicant_username} title={`${r.applicant_username} wants to join ${r.team_name}`} meta={`${r.hackathon_title}${r.message ? ` · ${r.message}` : ''}`}
                      right={r.status === 'pending' ? <div className="flex gap-2"><Button size="sm" variant="primary" icon={Check} disabled={busy} onClick={() => act(() => hackathonsApi.reviewJoinRequest(r.id, 'accepted'), 'Request accepted.')}>Accept</Button><Button size="sm" icon={X} disabled={busy} onClick={() => act(() => hackathonsApi.reviewJoinRequest(r.id, 'rejected'), 'Request rejected.')}>Reject</Button></div> : <Status value={r.status} />} />
                  ))}
                  <h2 className="font-bold text-[17px] mt-6 mb-3">Your requests</h2>
                  {data.myReqs.length === 0 ? none('You have not asked to join a team.') : data.myReqs.map((r) => (
                    <Row key={r.id} title={`Team #${r.team}`} meta={timeAgo(r.created_at)} right={<div className="flex items-center gap-2"><Status value={r.status} />{r.status === 'pending' && <Button size="sm" disabled={busy} onClick={() => act(() => hackathonsApi.withdrawJoinRequest(r.id), 'Request withdrawn.')}>Withdraw</Button>}</div>} />
                  ))}
                </>)}

                {tab === 'registrations' && (<>
                  <h2 className="font-bold text-[17px] mb-3">Events</h2>
                  {data.eventRegs.length === 0 ? none('You have not registered for an event.') : data.eventRegs.map((r) => <Row key={r.id} to={`/events/${r.event}`} title={data.eventTitles[r.event] || `Event #${r.event}`} meta={`Registered ${fmtDate(r.registered_at)}`} right={<Status value={r.status} />} />)}
                  <h2 className="font-bold text-[17px] mt-6 mb-3">Hackathons</h2>
                  {data.hackRegs.length === 0 ? none('You have not registered for a hackathon.') : data.hackRegs.map((r) => <Row key={r.id} to={`/hackathons/${r.hackathon}`} title={data.hackTitles[r.hackathon] || `Hackathon #${r.hackathon}`} meta={r.team_name ? `With team ${r.team_name}` : 'As an individual'} right={<Status value={r.status} />} />)}
                </>)}
              </section>
            </>
          );
        })()}
      </Async>
    </div>
  );
}
