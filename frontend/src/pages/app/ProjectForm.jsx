import { useState } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { ArrowLeft, Plus, Trash2 } from 'lucide-react';
import { projectsApi, teamsApi } from '../../api/services';
import { errorMessage, fieldErrors } from '../../api/errors';
import { useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Checkbox, ChipInput, Input, Select, Textarea } from '../../components/ui/Field';
import Button from '../../components/ui/Button';
import { Async, PageHeader } from '../../components/ui/Feedback';

const blank = { project_name: '', short_description: '', project_bio: '', problem_statement: '', tech_stack: [], members_needed: 2, beginner_friendly: false, learning_opportunities: '', status: 'recruiting' };

export default function ProjectForm() {
  const { id } = useParams();
  const editing = !!id;
  const { me } = useAuth();
  const nav = useNavigate();
  const toast = useToast();
  const [f, setF] = useState(blank);
  const [roles, setRoles] = useState([]);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [busy, setBusy] = useState(false);

  const loaded = useFetch(async () => {
    const p = await projectsApi.get(id);
    if (p.owner !== me.username) throw Object.assign(new Error('x'), { response: { status: 403, data: { detail: 'Only the project owner can edit this project.' } } });
    setF({ ...blank, ...p, tech_stack: p.tech_stack || [] });
    return p;
  }, [id], { enabled: editing });

  const set = (k) => (e) => { const v = e.target.type === 'checkbox' ? e.target.checked : e.target.value; setF((s) => ({ ...s, [k]: v })); setErrors((s) => ({ ...s, [k]: '' })); };

  const validate = () => {
    const v = {};
    if (!f.project_name.trim()) v.project_name = 'Give your project a name.';
    if (!f.short_description.trim()) v.short_description = 'Add a one-line summary.';
    else if (f.short_description.length > 300) v.short_description = 'Keep this under 300 characters.';
    if (!f.project_bio.trim()) v.project_bio = 'Describe what you are building.';
    if (!f.tech_stack.length) v.tech_stack = 'Add at least one technology.';
    if (!(Number(f.members_needed) >= 1)) v.members_needed = 'You need at least one more member.';
    return v;
  };

  const submit = async (e) => {
    e.preventDefault();
    const v = validate(); setErrors(v); setFormError('');
    if (Object.keys(v).length) return;
    const payload = {
      project_name: f.project_name.trim(), short_description: f.short_description.trim(), project_bio: f.project_bio.trim(),
      problem_statement: f.problem_statement.trim(), tech_stack: f.tech_stack, members_needed: Number(f.members_needed),
      beginner_friendly: f.beginner_friendly, learning_opportunities: f.learning_opportunities.trim(),
      ...(editing ? { status: f.status } : {}),
    };
    setBusy(true);
    try {
      if (editing) {
        await projectsApi.update(id, payload);
        toast.success('Project updated.');
        nav(`/projects/${id}`);
        return;
      }
      const created = await projectsApi.create(payload);
      // The team is what accepted applicants join, so it is created together with the project.
      let teamFailed = false;
      try { await teamsApi.create(created.id); } catch { teamFailed = true; }
      let roleFailed = false;
      for (const r of roles.filter((x) => x.title.trim())) {
        try { await projectsApi.addRole(created.id, { title: r.title.trim(), description: r.description.trim(), position_count: Number(r.position_count) || 1 }); }
        catch { roleFailed = true; }
      }
      toast.success('Project created.');
      if (teamFailed || roleFailed) toast.error(teamFailed ? 'The project was created, but its team could not be created. Open the project and try again.' : 'The project was created, but some roles could not be saved. Add them from the project page.');
      nav(`/projects/${created.id}`);
    } catch (err) {
      const fe = fieldErrors(err); setErrors(fe);
      const known = Object.keys(blank);
      if (!Object.keys(fe).length || Object.keys(fe).some((k) => !known.includes(k))) setFormError(errorMessage(err));
    } finally { setBusy(false); }
  };

  return (
    <Async loading={editing && loaded.loading} error={editing ? loaded.error : ''} onRetry={loaded.reload}>
      <PageHeader title={editing ? 'Edit project' : 'New project'} subtitle={editing ? null : 'You will be listed as the owner automatically.'}
        back={<Link to={editing ? `/projects/${id}` : '/projects'} className="inline-flex items-center gap-1.5 text-muted hover:text-ink text-[14px] mb-3"><ArrowLeft size={15} />Back</Link>} />
      <form onSubmit={submit} noValidate className="flex flex-col gap-6 max-w-[760px]">
        {formError && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{formError}</p>}
        <section className="card flex flex-col gap-4">
          <Input label="Project name" value={f.project_name} onChange={set('project_name')} error={errors.project_name} maxLength={200} />
          <Input label="Short description" hint={`${f.short_description.length}/300. Shown on project cards.`} value={f.short_description} onChange={set('short_description')} error={errors.short_description} maxLength={300} />
          <Textarea label="Project bio" rows={5} hint="What are you building and why does it matter?" value={f.project_bio} onChange={set('project_bio')} error={errors.project_bio} />
          <Textarea label="Problem statement" optional rows={3} value={f.problem_statement} onChange={set('problem_statement')} error={errors.problem_statement} />
        </section>
        <section className="card flex flex-col gap-4">
          <ChipInput label="Technology stack" placeholder="Type a technology and press Enter" value={f.tech_stack} onChange={(v) => { setF((s) => ({ ...s, tech_stack: v })); setErrors((s) => ({ ...s, tech_stack: '' })); }} error={errors.tech_stack} />
          <Input label="Members needed" type="number" min="1" max="50" inputMode="numeric" hint="How many people you want to add, not counting yourself." value={f.members_needed} onChange={set('members_needed')} error={errors.members_needed} />
          <Textarea label="Learning opportunities" optional rows={3} hint="What will new members learn?" value={f.learning_opportunities} onChange={set('learning_opportunities')} error={errors.learning_opportunities} />
          <Checkbox label="Beginner friendly" hint="Shows a badge and lets beginners filter for your project." checked={f.beginner_friendly} onChange={set('beginner_friendly')} />
          {editing && (
            <Select label="Status" value={f.status} onChange={set('status')} error={errors.status}>
              <option value="recruiting">Recruiting</option><option value="in_progress">In progress</option><option value="paused">Paused</option><option value="completed">Completed</option>
            </Select>
          )}
        </section>
        {!editing && (
          <section className="card flex flex-col gap-4">
            <div><h2 className="font-display font-bold text-[18px]">Roles you need</h2><p className="text-muted text-[14px]">Optional. Applicants pick one of these when they apply. You can add required skills on the project page.</p></div>
            {roles.map((r, i) => (
              <div key={i} className="grid sm:grid-cols-[1fr_110px_auto] gap-3 items-start">
                <Input label="Role title" value={r.title} onChange={(e) => setRoles((s) => s.map((x, j) => (j === i ? { ...x, title: e.target.value } : x)))} />
                <Input label="Seats" type="number" min="1" value={r.position_count} onChange={(e) => setRoles((s) => s.map((x, j) => (j === i ? { ...x, position_count: e.target.value } : x)))} />
                <button type="button" aria-label="Remove role" onClick={() => setRoles((s) => s.filter((_, j) => j !== i))} className="h-[44px] w-[44px] sm:mt-[26px] grid place-items-center rounded-xl border border-line text-muted hover:text-bad"><Trash2 size={17} /></button>
                <div className="sm:col-span-3"><Input label="What this role does" optional value={r.description} onChange={(e) => setRoles((s) => s.map((x, j) => (j === i ? { ...x, description: e.target.value } : x)))} /></div>
              </div>
            ))}
            <div><Button icon={Plus} size="sm" onClick={() => setRoles((s) => [...s, { title: '', description: '', position_count: 1 }])}>Add a role</Button></div>
          </section>
        )}
        <div className="flex gap-3"><Button variant="primary" type="submit" loading={busy}>{editing ? 'Save changes' : 'Create project'}</Button><Button to={editing ? `/projects/${id}` : '/projects'} disabled={busy}>Cancel</Button></div>
      </form>
    </Async>
  );
}
