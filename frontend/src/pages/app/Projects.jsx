import { useEffect, useMemo } from 'react';
import { useSearchParams } from 'react-router-dom';
import { FolderKanban, Plus, Search, X } from 'lucide-react';
import { projectsApi } from '../../api/services';
import { useDebounced, useFetch } from '../../hooks/useFetch';
import { Async, PageHeader } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import ProjectCard from '../../components/cards/ProjectCard';
import { useState } from 'react';

const STATUSES = [['', 'Any status'], ['recruiting', 'Recruiting'], ['in_progress', 'In progress'], ['completed', 'Completed'], ['paused', 'Paused']];

export default function Projects() {
  const [params, setParams] = useSearchParams();
  const [search, setSearch] = useState(params.get('search') || '');
  const tech = params.get('tech') || '';
  const status = params.get('status') || '';
  const beginner = params.get('beginner') === '1';
  const debounced = useDebounced(search, 350);

  useEffect(() => { setSearch(params.get('search') || ''); }, [params.get('search')]); // eslint-disable-line react-hooks/exhaustive-deps
  const update = (patch) => {
    const next = new URLSearchParams(params);
    Object.entries(patch).forEach(([k, v]) => (v ? next.set(k, v) : next.delete(k)));
    setParams(next, { replace: true });
  };
  useEffect(() => { if ((params.get('search') || '') !== debounced) update({ search: debounced }); }, [debounced]); // eslint-disable-line react-hooks/exhaustive-deps

  const { data, loading, error, reload } = useFetch(
    () => projectsApi.list({ search: params.get('search') || '', tech, status, beginner_friendly: beginner ? 'true' : '' }),
    [params.toString()],
    { initial: [] },
  );
  const allTech = useMemo(() => [...new Set((data || []).flatMap((p) => p.tech_stack || []))].sort(), [data]);
  const filtered = !!(params.get('search') || tech || status || beginner);

  return (
    <div>
      <PageHeader title="Projects" subtitle="Find a project that needs your skills, or start your own."
        actions={<Button variant="primary" to="/projects/new" icon={Plus}>New project</Button>} />
      <div className="flex flex-col lg:flex-row gap-3 mb-6">
        <label className="flex items-center gap-2.5 h-[44px] px-3.5 bg-card border border-line rounded-xl flex-1 focus-within:border-accent2">
          <Search size={17} className="text-muted" />
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search by name or description" aria-label="Search projects" className="bg-transparent outline-none flex-1 min-w-0" />
          {search && <button onClick={() => setSearch('')} aria-label="Clear search" className="text-muted hover:text-ink"><X size={16} /></button>}
        </label>
        <select aria-label="Technology" className="input lg:w-[190px]" value={tech} onChange={(e) => update({ tech: e.target.value })}>
          <option value="">Any technology</option>
          {tech && !allTech.includes(tech) && <option value={tech}>{tech}</option>}
          {allTech.map((t) => <option key={t} value={t}>{t}</option>)}
        </select>
        <select aria-label="Status" className="input lg:w-[170px]" value={status} onChange={(e) => update({ status: e.target.value })}>
          {STATUSES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
        <button aria-pressed={beginner} onClick={() => update({ beginner: beginner ? '' : '1' })}
          className={`btn ${beginner ? '!border-accent !text-accent2' : ''}`}>Beginner friendly</button>
        {filtered && <Button onClick={() => { setSearch(''); setParams({}, { replace: true }); }}>Clear filters</Button>}
      </div>
      <Async loading={loading} error={error} onRetry={reload} empty={!data?.length}
        emptyProps={{ icon: FolderKanban, title: filtered ? 'No projects match these filters' : 'No projects yet', text: filtered ? 'Try a different search or clear the filters.' : 'Be the first to post a project.', action: filtered ? <Button onClick={() => { setSearch(''); setParams({}, { replace: true }); }}>Clear filters</Button> : <Button variant="primary" to="/projects/new">Create a project</Button> }}>
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">{data.map((p) => <ProjectCard key={p.id} p={p} />)}</div>
      </Async>
    </div>
  );
}
