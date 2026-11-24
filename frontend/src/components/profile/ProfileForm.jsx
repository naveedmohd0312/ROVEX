import { useEffect, useMemo, useState } from 'react';
import { Plus, X } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { profileApi, skillsApi } from '../../api/services';
import { errorMessage, fieldErrors } from '../../api/errors';
import { useFetch } from '../../hooks/useFetch';
import { Input, Select, Textarea } from '../ui/Field';
import Button from '../ui/Button';
import { Loader } from '../ui/Feedback';
import { NOT_EMPLOYED, employmentOf, joinBio, splitBio } from '../../lib/profileCodec';

const thisYear = new Date().getFullYear();
const YEARS = Array.from({ length: 12 }, (_, i) => thisYear - 2 + i);
const LEVELS = [['beginner', 'Beginner'], ['intermediate', 'Intermediate'], ['advanced', 'Advanced']];

/** Skills picker backed by /skills/ (catalogue) and /my-skills/ (this user's skills). */
function SkillsEditor({ onChange }) {
  const catalog = useFetch(() => skillsApi.catalog(), []);
  const mine = useFetch(() => skillsApi.mine(), []);
  const [pick, setPick] = useState('');
  const [level, setLevel] = useState('beginner');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => { onChange?.(mine.data || []); }, [mine.data]); // eslint-disable-line react-hooks/exhaustive-deps
  const owned = new Set((mine.data || []).map((s) => s.skill));
  const options = (catalog.data || []).filter((s) => !owned.has(s.id));

  const add = async () => {
    if (!pick) return;
    setBusy(true); setErr('');
    try { await skillsApi.add({ skill: Number(pick), proficiency: level }); setPick(''); await mine.reload(); }
    catch (e) { setErr(errorMessage(e)); } finally { setBusy(false); }
  };
  const remove = async (id) => { try { await skillsApi.remove(id); await mine.reload(); } catch (e) { setErr(errorMessage(e)); } };

  if (catalog.loading || mine.loading) return <Loader label="Loading skills" />;
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap gap-2">
        {(mine.data || []).length === 0 && <p className="text-muted text-[14px]">No skills added yet.</p>}
        {(mine.data || []).map((s) => (
          <span key={s.id} className="chip !py-1.5">{s.skill_name}<span className="text-muted">· {s.proficiency}</span>
            <button type="button" onClick={() => remove(s.id)} aria-label={`Remove ${s.skill_name}`} className="text-muted hover:text-ink"><X size={14} /></button>
          </span>
        ))}
      </div>
      {(catalog.data || []).length === 0 ? (
        <p className="text-muted text-[13.5px]">The skill list is empty. An admin needs to add skills before you can pick them.</p>
      ) : (
        <div className="flex flex-col sm:flex-row gap-2.5">
          <select className="input sm:flex-1" value={pick} onChange={(e) => setPick(e.target.value)} aria-label="Skill">
            <option value="">Choose a skill</option>
            {options.map((s) => <option key={s.id} value={s.id}>{s.name}{s.category ? ` (${s.category})` : ''}</option>)}
          </select>
          <select className="input sm:w-[150px]" value={level} onChange={(e) => setLevel(e.target.value)} aria-label="Level">
            {LEVELS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
          <Button icon={Plus} onClick={add} loading={busy} disabled={!pick}>Add</Button>
        </div>
      )}
      {err && <p className="text-bad text-[13px]" role="alert">{err}</p>}
    </div>
  );
}

export default function ProfileForm({ submitLabel = 'Save profile', onSaved, onCancel, secondary }) {
  const { me, refreshProfile } = useAuth();
  const isStudent = me.account_type === 'student';
  const p = me.profile || {};
  const split = useMemo(() => splitBio(p.professional_bio || ''), []); // eslint-disable-line react-hooks/exhaustive-deps

  const [f, setF] = useState(() => (isStudent ? {
    college_name: p.college_name || '', degree: p.degree || '', department: p.department || '',
    graduation_year: p.graduation_year ?? '', student_bio: p.student_bio || '',
  } : {
    employment: employmentOf(p.company), job_title: p.job_title || '',
    company: p.company === NOT_EMPLOYED ? '' : p.company || '',
    years_of_experience: p.years_of_experience ?? '', bio: split.bio, past: split.past,
  }));
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => { setF((s) => ({ ...s, [k]: e.target.value })); setErrors((s) => ({ ...s, [k]: '' })); };

  const validate = () => {
    const v = {};
    if (isStudent) {
      if (!f.college_name.trim()) v.college_name = 'Enter your college or university.';
      if (f.graduation_year !== '' && (Number(f.graduation_year) < 1990 || Number(f.graduation_year) > 2100)) v.graduation_year = 'Enter a valid year.';
    } else {
      if (!f.job_title.trim()) v.job_title = 'Enter your professional title.';
      if (f.employment === 'working' && !f.company.trim()) v.company = 'Enter your current company, or choose "Not working right now".';
      if (f.years_of_experience !== '' && (Number(f.years_of_experience) < 0 || Number(f.years_of_experience) > 60)) v.years_of_experience = 'Enter a number between 0 and 60.';
    }
    return v;
  };

  const submit = async (e) => {
    e.preventDefault();
    const v = validate(); setErrors(v); setFormError('');
    if (Object.keys(v).length) return;
    const payload = isStudent ? {
      college_name: f.college_name.trim(), degree: f.degree.trim(), department: f.department.trim(),
      graduation_year: f.graduation_year === '' ? null : Number(f.graduation_year), student_bio: f.student_bio.trim(),
    } : {
      job_title: f.job_title.trim(),
      company: f.employment === 'between' ? NOT_EMPLOYED : f.company.trim(),
      years_of_experience: f.years_of_experience === '' ? null : Number(f.years_of_experience),
      professional_bio: joinBio(f.bio, f.past),
    };
    setBusy(true);
    try {
      await profileApi.update(payload);
      await refreshProfile();
      onSaved?.();
    } catch (err) {
      const fe = fieldErrors(err); setErrors(fe);
      if (!Object.keys(fe).length) setFormError(errorMessage(err));
    } finally { setBusy(false); }
  };

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-6">
      {formError && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{formError}</p>}

      <section className="card flex flex-col gap-4">
        <h2 className="font-display font-bold text-[18px]">{isStudent ? 'Education' : 'Work'}</h2>
        {isStudent ? (<>
          <Input label="College or university" value={f.college_name} onChange={set('college_name')} error={errors.college_name} />
          <div className="grid sm:grid-cols-2 gap-4">
            <Input label="Degree" optional placeholder="B.Tech" value={f.degree} onChange={set('degree')} error={errors.degree} />
            <Input label="Department or branch" optional placeholder="Computer Science" value={f.department} onChange={set('department')} error={errors.department} />
          </div>
          <Select label="Graduation year" optional value={f.graduation_year} onChange={set('graduation_year')} error={errors.graduation_year}>
            <option value="">Select year</option>
            {YEARS.map((y) => <option key={y} value={y}>{y}</option>)}
          </Select>
        </>) : (<>
          <Input label="Professional title" placeholder="Full-stack developer" value={f.job_title} onChange={set('job_title')} error={errors.job_title} />
          <Select label="Current status" value={f.employment} onChange={set('employment')}>
            <option value="working">Working at a company</option>
            <option value="between">Not working right now</option>
          </Select>
          {f.employment === 'working' && <Input label="Current company" value={f.company} onChange={set('company')} error={errors.company} />}
          <Input label="Total years of experience" type="number" min="0" max="60" inputMode="numeric" value={f.years_of_experience} onChange={set('years_of_experience')} error={errors.years_of_experience} />
          <Textarea label="Past companies and experience" optional rows={4}
            hint="Company, role, dates and what you worked on. One role per line works well."
            value={f.past} onChange={set('past')} />
        </>)}
        <Textarea label={isStudent ? 'About you' : 'Professional bio'} optional rows={4}
          value={isStudent ? f.student_bio : f.bio} onChange={set(isStudent ? 'student_bio' : 'bio')}
          error={errors.student_bio || errors.professional_bio} />
      </section>

      <section className="card flex flex-col gap-3">
        <div><h2 className="font-display font-bold text-[18px]">Skills</h2><p className="text-muted text-[14px]">Skills are saved as you add them.</p></div>
        <SkillsEditor />
      </section>

      <div className="flex flex-wrap items-center gap-3">
        <Button variant="primary" type="submit" loading={busy}>{submitLabel}</Button>
        {onCancel && <Button onClick={onCancel} disabled={busy}>Cancel</Button>}
        {secondary}
      </div>
    </form>
  );
}
