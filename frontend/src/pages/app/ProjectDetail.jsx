import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Check, Pencil, Plus, Sparkles, Trash2, X } from 'lucide-react';
import { projectsApi, skillsApi, teamsApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Async } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import Modal, { ConfirmModal } from '../../components/ui/Modal';
import { Input, Select, Textarea } from '../../components/ui/Field';
import { Avatar, Chips, SeatDots, Tabs } from '../../components/ui/Misc';
import { fmtDate, timeAgo } from '../../lib/format';

export default function ProjectDetail() {
  const { id } = useParams();
  const { me } = useAuth();
  const nav = useNavigate();
  const toast = useToast();
  const [tab, setTab] = useState('overview');
  const [applyOpen, setApplyOpen] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [busy, run] = useAction();

  const { data, loading, error, reload } = useFetch(async () => {
    const project = await projectsApi.get(id);
    const isOwner = project.owner === me.username;
    const [roles, myApps, teams, applications] = await Promise.all([
      projectsApi.roles(id).catch(() => []),
      projectsApi.myApplications().catch(() => []),
      teamsApi.mine().catch(() => []),
      isOwner ? projectsApi.applications(id).catch(() => []) : Promise.resolve([]),
    ]);
    return { project, roles, myApp: myApps.find((a) => a.project === Number(id)), team: teams.find((t) => t.project === Number(id)), applications, isOwner };
  }, [id]);

  const act = (fn, ok) => run(async () => {
    try { await fn(); if (ok) toast.success(ok); await reload(); } catch (e) { toast.error(errorMessage(e)); }
  });

  return (
    <Async loading={loading && !data} error={error} onRetry={reload}>
      {data && (() => {
        const { project: p, roles, myApp, team, applications, isOwner } = data;
        const isMember = !!team?.members?.some((m) => m.user === me.id);
        const teamId = team?.id ?? p.team_id ?? null; // team_id only exists if the backend serializer exposes it
        const pending = applications.filter((a) => a.status === 'pending');
        const canApply = !isOwner && !myApp && !isMember && p.status === 'recruiting' && (p.available_positions ?? 1) > 0;
        const tabs = [{ value: 'overview', label: 'Overview' }, { value: 'team', label: 'Team', count: team?.members?.length ?? p.current_members }, { value: 'roles', label: 'Roles', count: roles.length }];
        if (isOwner) tabs.push({ value: 'applications', label: 'Applications', count: pending.length || undefined });

        return (
          <div>
            <Link to="/projects" className="inline-flex items-center gap-1.5 text-muted hover:text-ink text-[14px] mb-3"><ArrowLeft size={15} />Projects</Link>
            <div className="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-6">
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2.5 mb-2"><Status value={p.team_status === 'team_full' ? 'team_full' : p.status} />{p.beginner_friendly && <span className="inline-flex items-center gap-1.5 text-[12.5px] text-accent2 font-semibold"><Sparkles size={14} />Beginner friendly</span>}</div>
                <h1 className="page-title break-words">{p.project_name}</h1>
                <p className="text-muted mt-2 max-w-[70ch]">{p.short_description}</p>
                <p className="text-[13.5px] text-muted mt-2">Owner <Link to={`/profile`} className="text-ink">{p.owner}</Link> · Created {fmtDate(p.created_at)}</p>
              </div>
              <div className="flex flex-wrap gap-2.5 shrink-0">
                {isOwner && <><Button to={`/projects/${p.id}/edit`} icon={Pencil}>Edit</Button><Button variant="danger" icon={Trash2} onClick={() => setConfirmDelete(true)}>Delete</Button></>}
                {canApply && <Button variant="primary" onClick={() => setApplyOpen(true)}>Apply to this project</Button>}
                {myApp && <Status value={myApp.status} label={`Your application: ${myApp.status}`} />}
              </div>
            </div>

            {myApp?.status === 'accepted' && !isMember && (
              <div className="card !border-[#1f4d31] mb-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div><p className="font-semibold">You were accepted.</p><p className="text-muted text-[14px]">Join the team to become a member.</p></div>
                {teamId
                  ? <Button variant="primary" loading={busy} onClick={() => act(() => teamsApi.join(teamId), 'You joined the team.')}>Join the team</Button>
                  : <p className="text-[13px] text-muted max-w-[40ch]">The app cannot find this project's team yet. The backend needs to return the team id on projects (see BACKEND_GAPS.md).</p>}
              </div>
            )}
            {isMember && !isOwner && (
              <div className="card mb-5 flex items-center justify-between gap-3"><p className="font-semibold">You are on this team.</p>
                <Button variant="danger" size="sm" loading={busy} onClick={() => act(async () => { await teamsApi.leave(team.id); }, 'You left the team.')}>Leave team</Button></div>
            )}

            <Tabs tabs={tabs} value={tab} onChange={setTab} />

            {tab === 'overview' && (
              <div className="grid lg:grid-cols-[1fr_320px] gap-5">
                <div className="flex flex-col gap-5">
                  <section className="card"><h2 className="font-bold text-[18px] mb-2">About this project</h2><p className="whitespace-pre-line text-[#e4e4e7]">{p.project_bio}</p></section>
                  {p.problem_statement && <section className="card"><h2 className="font-bold text-[18px] mb-2">The problem</h2><p className="whitespace-pre-line text-[#e4e4e7]">{p.problem_statement}</p></section>}
                  {p.learning_opportunities && <section className="card"><h2 className="font-bold text-[18px] mb-2">What you will learn</h2><p className="whitespace-pre-line text-[#e4e4e7]">{p.learning_opportunities}</p></section>}
                </div>
                <aside className="flex flex-col gap-5">
                  <section className="card"><h2 className="font-bold text-[17px] mb-3">Technology</h2><Chips items={p.tech_stack} /></section>
                  <section className="card"><h2 className="font-bold text-[17px] mb-3">Team</h2><SeatDots filled={p.current_members} total={p.team_capacity} /><p className="text-muted text-[13.5px] mt-2">{p.available_positions} position{p.available_positions === 1 ? '' : 's'} available</p></section>
                </aside>
              </div>
            )}

            {tab === 'team' && (
              <section className="card">
                {!team ? <p className="text-muted">{isOwner ? 'This project has no team yet.' : 'Team members are shown to the owner and members.'}</p> : team.members.map((m) => (
                  <div key={m.id} className="flex items-center gap-3 py-2.5 border-t border-line first:border-0 first:pt-0">
                    <Avatar name={m.username} /><div className="flex-1 min-w-0"><p className="font-medium truncate">{m.username}</p><p className="text-muted text-[13px] capitalize">{m.role || m.account_type}</p></div>
                  </div>
                ))}
                {isOwner && !team && <div className="mt-3"><Button variant="primary" loading={busy} onClick={() => act(() => teamsApi.create(p.id), 'Team created.')}>Create team</Button></div>}
              </section>
            )}

            {tab === 'roles' && <RolesPanel project={p} roles={roles} isOwner={isOwner} reload={reload} />}

            {tab === 'applications' && isOwner && (
              <section className="flex flex-col gap-3">
                {applications.length === 0 && <p className="text-muted card">No applications yet.</p>}
                {applications.map((a) => (
                  <div key={a.id} className="card flex flex-col sm:flex-row sm:items-center gap-3">
                    <Avatar name={a.applicant} />
                    <div className="flex-1 min-w-0"><p className="font-semibold">{a.applicant} <span className="text-muted font-normal">applied as</span> {a.role}</p>{a.message && <p className="text-[14px] text-muted mt-0.5 whitespace-pre-line">{a.message}</p>}<p className="text-[12.5px] text-muted mt-1">{timeAgo(a.created_at)}</p></div>
                    <div className="flex items-center gap-2 shrink-0">
                      <Status value={a.status} />
                      {a.status === 'pending' && <>
                        <Button size="sm" icon={Check} variant="primary" disabled={busy} onClick={() => act(() => projectsApi.setApplicationStatus(a.id, 'accepted'), 'Application accepted.')}>Accept</Button>
                        <Button size="sm" icon={X} disabled={busy} onClick={() => act(() => projectsApi.setApplicationStatus(a.id, 'rejected'), 'Application rejected.')}>Reject</Button>
                      </>}
                    </div>
                  </div>
                ))}
              </section>
            )}

            <ApplyModal open={applyOpen} onClose={() => setApplyOpen(false)} project={p} roles={roles} onDone={() => { setApplyOpen(false); toast.success('Application sent.'); reload(); }} />
            <ConfirmModal open={confirmDelete} danger title="Delete this project?" text="This removes the project, its team and all applications. This cannot be undone." confirmLabel="Delete project" loading={busy}
              onClose={() => setConfirmDelete(false)}
              onConfirm={() => run(async () => { try { await projectsApi.remove(p.id); toast.success('Project deleted.'); nav('/projects', { replace: true }); } catch (e) { toast.error(errorMessage(e)); setConfirmDelete(false); } })} />
          </div>
        );
      })()}
    </Async>
  );
}

function ApplyModal({ open, onClose, project, roles, onDone }) {
  const [role, setRole] = useState('');
  const [custom, setCustom] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const active = roles.filter((r) => r.is_active);
  const chosen = active.length ? role : custom;

  const submit = async () => {
    if (!chosen.trim()) { setError(active.length ? 'Choose the role you are applying for.' : 'Tell the owner which role you want.'); return; }
    setBusy(true); setError('');
    try { await projectsApi.apply({ project: project.id, role: chosen.trim(), message: message.trim() }); onDone(); }
    catch (e) { setError(errorMessage(e)); } finally { setBusy(false); }
  };
  return (
    <Modal open={open} onClose={onClose} title={`Apply to ${project.project_name}`}
      footer={<><Button onClick={onClose} disabled={busy}>Cancel</Button><Button variant="primary" loading={busy} onClick={submit}>Send application</Button></>}>
      <div className="flex flex-col gap-4">
        {active.length ? (
          <Select label="Role" value={role} onChange={(e) => setRole(e.target.value)}><option value="">Choose a role</option>{active.map((r) => <option key={r.id} value={r.title}>{r.title}</option>)}</Select>
        ) : <Input label="Role you want" placeholder="Frontend developer" value={custom} onChange={(e) => setCustom(e.target.value)} />}
        <Textarea label="Message to the owner" optional rows={4} placeholder="Why are you a good fit?" value={message} onChange={(e) => setMessage(e.target.value)} />
        {error && <p className="text-bad text-[13.5px]" role="alert">{error}</p>}
      </div>
    </Modal>
  );
}

function RolesPanel({ project, roles, isOwner, reload }) {
  const toast = useToast();
  const [add, setAdd] = useState(false);
  const [f, setF] = useState({ title: '', description: '', position_count: 1 });
  const [busy, run] = useAction();
  const catalog = useFetch(() => skillsApi.catalog(), [], { initial: [], enabled: isOwner });
  const [skillFor, setSkillFor] = useState(null);
  const [skill, setSkill] = useState({ skill: '', required_level: 'beginner' });

  const act = (fn, ok) => run(async () => { try { await fn(); if (ok) toast.success(ok); await reload(); } catch (e) { toast.error(errorMessage(e)); } });
  const save = () => {
    if (!f.title.trim()) { toast.error('Give the role a title.'); return; }
    act(async () => { await projectsApi.addRole(project.id, { title: f.title.trim(), description: f.description.trim(), position_count: Number(f.position_count) || 1 }); setAdd(false); setF({ title: '', description: '', position_count: 1 }); }, 'Role added.');
  };

  return (
    <section className="flex flex-col gap-3">
      {roles.length === 0 && <p className="card text-muted">No roles have been listed.</p>}
      {roles.map((r) => (
        <div key={r.id} className="card">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0"><p className="font-bold text-[17px]">{r.title} <span className="text-muted font-normal text-[14px]">· {r.position_count} seat{r.position_count === 1 ? '' : 's'}</span></p>{r.description && <p className="text-muted text-[14.5px] mt-1">{r.description}</p>}</div>
            {isOwner && <Button size="sm" variant="danger" icon={Trash2} disabled={busy} aria-label={`Delete role ${r.title}`} onClick={() => act(() => projectsApi.removeRole(r.id), 'Role removed.')} />}
          </div>
          <div className="flex flex-wrap gap-1.5 mt-3">
            {(r.required_skills || []).map((s) => (
              <span key={s.id} className="chip">{s.skill_name}<span className="text-muted">· {s.required_level}</span>
                {isOwner && <button aria-label={`Remove ${s.skill_name}`} className="text-muted hover:text-ink" onClick={() => act(() => projectsApi.removeRoleSkill(s.id))}><X size={13} /></button>}</span>
            ))}
            {isOwner && <button className="chip hover:border-accent2" onClick={() => setSkillFor(skillFor === r.id ? null : r.id)}><Plus size={13} />Required skill</button>}
          </div>
          {isOwner && skillFor === r.id && (
            <div className="flex flex-col sm:flex-row gap-2.5 mt-3">
              <select className="input sm:flex-1" aria-label="Skill" value={skill.skill} onChange={(e) => setSkill({ ...skill, skill: e.target.value })}>
                <option value="">{catalog.data.length ? 'Choose a skill' : 'No skills in the catalogue yet'}</option>
                {catalog.data.filter((c) => !(r.required_skills || []).some((s) => s.skill === c.id)).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              <select className="input sm:w-[150px]" aria-label="Required level" value={skill.required_level} onChange={(e) => setSkill({ ...skill, required_level: e.target.value })}><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select>
              <Button variant="primary" disabled={!skill.skill || busy} onClick={() => act(async () => { await projectsApi.addRoleSkill(r.id, { skill: Number(skill.skill), required_level: skill.required_level }); setSkill({ skill: '', required_level: 'beginner' }); setSkillFor(null); }, 'Skill added.')}>Add</Button>
            </div>
          )}
        </div>
      ))}
      {isOwner && (add ? (
        <div className="card flex flex-col gap-3.5">
          <Input label="Role title" value={f.title} onChange={(e) => setF({ ...f, title: e.target.value })} />
          <Input label="Seats" type="number" min="1" value={f.position_count} onChange={(e) => setF({ ...f, position_count: e.target.value })} />
          <Textarea label="What this role does" optional rows={3} value={f.description} onChange={(e) => setF({ ...f, description: e.target.value })} />
          <div className="flex gap-2.5"><Button variant="primary" loading={busy} onClick={save}>Add role</Button><Button onClick={() => setAdd(false)}>Cancel</Button></div>
        </div>
      ) : <div><Button icon={Plus} onClick={() => setAdd(true)}>Add a role</Button></div>)}
    </section>
  );
}
