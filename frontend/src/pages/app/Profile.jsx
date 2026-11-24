import { Link } from 'react-router-dom';
import { Briefcase, GraduationCap, Pencil, Share2 } from 'lucide-react';
import { projectsApi, skillsApi } from '../../api/services';
import { useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import { Async, PageHeader } from '../../components/ui/Feedback';
import { Avatar } from '../../components/ui/Misc';
import { NOT_EMPLOYED, splitBio } from '../../lib/profileCodec';

export default function Profile() {
  const { me, isOrganizer } = useAuth();
  const toast = useToast();
  const isStudent = me.account_type === 'student';
  const p = me.profile || {};
  const { data, loading, error, reload } = useFetch(async () => {
    const [skills, projects] = await Promise.all([skillsApi.mine(), projectsApi.list()]);
    return { skills, projects: projects.filter((x) => x.owner === me.username) };
  }, [me.username]);
  const { bio, past } = splitBio(p.professional_bio || '');
  const employed = p.company && p.company !== NOT_EMPLOYED;

  const share = async () => {
    // There is no public profile page in the backend yet, so sharing copies the platform link only.
    try { await navigator.clipboard.writeText(window.location.origin); toast.success('Link to ROVEX copied.'); } catch { toast.error('Could not copy the link.'); }
  };

  return (
    <div className="max-w-[860px]">
      <PageHeader title="Profile" actions={<><Button icon={Share2} onClick={share}>Share</Button><Button variant="primary" icon={Pencil} to="/profile/edit">Edit profile</Button></>} />
      <section className="card flex flex-col sm:flex-row gap-5 sm:items-center">
        <Avatar name={me.username} size={72} me />
        <div className="min-w-0">
          <h2 className="font-display font-bold text-[26px] break-words">{me.username}</h2>
          <p className="text-muted capitalize">{me.account_type}{isOrganizer ? ' · Verified organizer' : ''}</p>
          {isStudent ? (
            <p className="mt-2 inline-flex items-center gap-2"><GraduationCap size={17} className="text-accent" />{[p.degree, p.department].filter(Boolean).join(', ') || 'Add your degree'}</p>
          ) : (
            <p className="mt-2 inline-flex items-center gap-2"><Briefcase size={17} className="text-accent" />{p.job_title || 'Add your professional title'}{employed ? ` at ${p.company}` : ''}</p>
          )}
        </div>
      </section>

      <div className="grid sm:grid-cols-2 gap-4 mt-4">
        {isStudent ? (<>
          <Fact label="College or university" value={p.college_name} />
          <Fact label="Graduation year" value={p.graduation_year} />
        </>) : (<>
          <Fact label="Current company" value={employed ? p.company : p.company === NOT_EMPLOYED ? 'Not working right now' : ''} />
          <Fact label="Years of experience" value={p.years_of_experience != null ? `${p.years_of_experience} years` : ''} />
        </>)}
      </div>

      <section className="card mt-4"><h3 className="font-bold text-[17px] mb-2">{isStudent ? 'About' : 'Professional bio'}</h3>
        <p className="whitespace-pre-line text-[#e4e4e7]">{(isStudent ? p.student_bio : bio) || <span className="text-muted">Nothing here yet.</span>}</p></section>

      {!isStudent && (
        <section className="card mt-4"><h3 className="font-bold text-[17px] mb-2">Past experience</h3>
          <p className="whitespace-pre-line text-[#e4e4e7]">{past || <span className="text-muted">No past experience added.</span>}</p></section>
      )}

      <Async loading={loading} error={error} onRetry={reload}>
        {data && (<>
          <section className="card mt-4"><h3 className="font-bold text-[17px] mb-3">Skills</h3>
            {data.skills.length === 0 ? <p className="text-muted">No skills added. <Link to="/profile/edit" className="link">Add skills</Link></p> :
              <div className="flex flex-wrap gap-2">{data.skills.map((s) => <span key={s.id} className="chip !py-1.5">{s.skill_name}<span className="text-muted">· {s.proficiency}</span></span>)}</div>}
          </section>
          <section className="card mt-4"><h3 className="font-bold text-[17px] mb-3">Projects</h3>
            {data.projects.length === 0 ? <p className="text-muted">No projects yet.</p> : data.projects.map((x) => (
              <Link key={x.id} to={`/projects/${x.id}`} className="flex items-center gap-3 py-2.5 border-t border-line first:border-0 first:pt-0"><p className="flex-1 font-medium truncate">{x.project_name}</p><Status value={x.status} /></Link>
            ))}
          </section>
        </>)}
      </Async>
    </div>
  );
}

function Fact({ label, value }) {
  return <div className="card !p-4"><p className="text-[13px] text-muted">{label}</p><p className="font-medium mt-0.5">{value || <span className="text-muted font-normal">Not added</span>}</p></div>;
}
