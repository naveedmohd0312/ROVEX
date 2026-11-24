import { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Bell, CalendarDays, Plus, Trophy, Users } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useFetch } from '../../hooks/useFetch';
import { eventsApi, hackathonsApi, notificationsApi, projectsApi, skillsApi, teamsApi } from '../../api/services';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import { Empty, ErrorState, Loader } from '../../components/ui/Feedback';
import { SeatRow } from '../../components/ui/Misc';
import ProjectCard from '../../components/cards/ProjectCard';
import { fmtDate, fmtRange, isPast, timeAgo } from '../../lib/format';

function greeting() {
  const h = new Date().getHours();
  return h < 5 ? 'Hello' : h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
}

function Section({ title, to, children }) {
  return (
    <section className="mt-8">
      <div className="flex items-baseline justify-between mb-3.5">
        <h2 className="font-display font-bold text-[22px] tracking-tight">{title}</h2>
        {to && <Link to={to} className="link text-[14px]">See all</Link>}
      </div>
      {children}
    </section>
  );
}

export default function Dashboard() {
  const { me } = useAuth();
  const data = useFetch(async () => {
    const [projects, myApps, teams, events, hacks, notes, skills] = await Promise.all([
      projectsApi.list(), projectsApi.myApplications(), teamsApi.mine(), eventsApi.list(), hackathonsApi.list(),
      notificationsApi.list(), skillsApi.mine().catch(() => []),
    ]);
    // Find open seats on hackathon teams (real data only): look at the next few upcoming hackathons.
    const upcoming = hacks.filter((h) => h.status === 'upcoming' && !isPast(h.registration_deadline)).slice(0, 4);
    const teamLists = await Promise.all(upcoming.map((h) => hackathonsApi.teams(h.id).then((t) => t.map((x) => ({ ...x, hackathon_obj: h }))).catch(() => [])));
    return { projects, myApps, teams, events, hacks, notes, skills, hackTeams: teamLists.flat() };
  }, []);

  const view = useMemo(() => {
    if (!data.data) return null;
    const { projects, myApps, events, hacks, notes, skills, hackTeams } = data.data;
    const mine = projects.filter((p) => p.owner === me.username);
    const others = projects.filter((p) => p.owner !== me.username && p.status === 'recruiting' && (p.available_positions ?? 1) > 0);
    const skillNames = new Set(skills.map((s) => s.skill_name?.toLowerCase()));
    const score = (p) => (p.tech_stack || []).filter((t) => skillNames.has(t.toLowerCase())).length;
    const recommended = [...others].sort((a, b) => score(b) - score(a) || b.id - a.id).slice(0, 3);
    const popular = [...projects].sort((a, b) => (b.current_members ?? 0) - (a.current_members ?? 0)).slice(0, 3);
    const openTeams = hackTeams
      .filter((t) => !t.members.some((m) => m.user === me.id) && t.members.length < t.hackathon_obj.max_team_size)
      .sort((a, b) => new Date(a.hackathon_obj.start_date) - new Date(b.hackathon_obj.start_date));
    return {
      mine, recommended, popular, openTeams,
      hero: openTeams[0],
      pendingApps: myApps.filter((a) => a.status === 'pending').length,
      upcomingEvents: events.filter((e) => e.status === 'upcoming').slice(0, 4),
      upcomingHacks: hacks.filter((h) => h.status === 'upcoming').slice(0, 3),
      notes: notes.slice(0, 5), myApps: myApps.slice(0, 4),
    };
  }, [data.data, me]);

  const profileName = me.username;
  const sub = view && (view.hero ? `${view.hero.hackathon_obj.title} has a team looking for builders.` : view.pendingApps ? `You have ${view.pendingApps} pending application${view.pendingApps > 1 ? 's' : ''}.` : 'Here is what is happening on ROVEX.');

  return (
    <div>
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
        <div><h1 className="page-title">{greeting()}, {profileName}</h1><p className="text-muted mt-1.5">{sub || 'Loading your dashboard'}</p></div>
        <Button variant="primary" to="/projects/new" icon={Plus} className="lg:hidden">New project</Button>
      </div>

      {data.loading && <Loader label="Loading your dashboard" />}
      {data.error && <ErrorState message={data.error} onRetry={data.reload} />}

      {view && (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            {view.hero ? (
              <section className="lg:col-span-8 lg:row-span-2 bg-accent text-[#111] rounded-[24px] lg:rounded-[28px] p-7 lg:p-10 flex flex-col justify-between gap-8 min-h-[320px] lg:min-h-[400px]" aria-labelledby="hero-t">
                <div>
                  <h2 id="hero-t" className="font-display font-bold text-[34px] lg:text-[52px] leading-[1.02] tracking-[-0.035em] max-w-[16ch]">
                    {view.hero.team_name} needs {view.hero.hackathon_obj.max_team_size - view.hero.members.length} more builder{view.hero.hackathon_obj.max_team_size - view.hero.members.length > 1 ? 's' : ''}.
                  </h2>
                  <p className="mt-4 text-[#2a1706] max-w-[46ch]">{view.hero.hackathon_obj.title}, {fmtRange(view.hero.hackathon_obj.start_date, view.hero.hackathon_obj.end_date)}. Teams of up to {view.hero.hackathon_obj.max_team_size}.{view.hero.hackathon_obj.registration_deadline ? ` Registration closes ${fmtDate(view.hero.hackathon_obj.registration_deadline)}.` : ''}</p>
                </div>
                <div>
                  <SeatRow names={view.hero.members.map((m) => m.username)} openSeats={view.hero.hackathon_obj.max_team_size - view.hero.members.length} />
                  <div className="flex flex-wrap gap-2.5 mt-6">
                    <Button variant="dark" to={`/hackathons/${view.hero.hackathon}`}>See the team</Button>
                    <Button variant="outlineDark" to="/hackathons">Browse hackathons</Button>
                  </div>
                </div>
              </section>
            ) : (
              <section className="lg:col-span-8 lg:row-span-2 bg-accent text-[#111] rounded-[24px] lg:rounded-[28px] p-7 lg:p-10 flex flex-col justify-between gap-8 min-h-[300px]">
                <div>
                  <h2 className="font-display font-bold text-[34px] lg:text-[52px] leading-[1.02] tracking-[-0.035em] max-w-[14ch]">Start something worth joining.</h2>
                  <p className="mt-4 text-[#2a1706] max-w-[46ch]">Post a project, describe the roles you need and let builders apply.</p>
                </div>
                <div className="flex flex-wrap gap-2.5">
                  <Button variant="dark" to="/projects/new">Create a project</Button>
                  <Button variant="outlineDark" to="/projects">Browse projects</Button>
                </div>
              </section>
            )}

            <section className="card lg:col-span-4">
              <h3 className="font-bold text-[17px] mb-3.5">Your applications</h3>
              {view.myApps.length === 0 ? <p className="text-muted text-[14.5px]">You have not applied to a project yet.</p> : view.myApps.map((a) => (
                <Link key={a.id} to={`/projects/${a.project}`} className="flex items-center gap-3 py-2.5 border-t border-line first:border-0 first:pt-0">
                  <div className="flex-1 min-w-0"><p className="font-medium truncate">{a.project_name}</p><p className="text-muted text-[13px] truncate">{a.role}</p></div>
                  <Status value={a.status} />
                </Link>
              ))}
            </section>

            <section className="card lg:col-span-4">
              <h3 className="font-bold text-[17px] mb-3.5">Your profile</h3>
              <ProfileSummary me={me} projects={view.mine.length} skills={data.data.skills.length} />
            </section>
          </div>

          <Section title="Recommended for you" to="/projects">
            {view.recommended.length ? <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">{view.recommended.map((p) => <ProjectCard key={p.id} p={p} />)}</div>
              : <Empty icon={Users} title="No open projects right now" text="When projects start recruiting they will show up here." action={<Button variant="primary" to="/projects/new">Create a project</Button>} />}
          </Section>

          <div className="grid lg:grid-cols-2 gap-4 mt-8">
            <section className="card">
              <div className="flex justify-between items-baseline mb-3.5"><h3 className="font-bold text-[17px]">Upcoming events</h3><Link to="/events" className="link text-[14px]">See all</Link></div>
              {view.upcomingEvents.length === 0 ? <p className="text-muted text-[14.5px]">No upcoming events yet.</p> : view.upcomingEvents.map((e) => <DateRow key={e.id} to={`/events/${e.id}`} date={e.start_date} title={e.title} meta={e.club_name} />)}
            </section>
            <section className="card">
              <div className="flex justify-between items-baseline mb-3.5"><h3 className="font-bold text-[17px]">Upcoming hackathons</h3><Link to="/hackathons" className="link text-[14px]">See all</Link></div>
              {view.upcomingHacks.length === 0 ? <p className="text-muted text-[14.5px]">No upcoming hackathons yet.</p> : view.upcomingHacks.map((h) => <DateRow key={h.id} to={`/hackathons/${h.id}`} date={h.start_date} title={h.title} meta={h.theme || h.club_name} />)}
            </section>
          </div>

          <div className="grid lg:grid-cols-2 gap-4 mt-4">
            <section className="card">
              <h3 className="font-bold text-[17px] mb-3.5">Popular projects</h3>
              {view.popular.length === 0 ? <p className="text-muted text-[14.5px]">No projects yet.</p> : view.popular.map((p) => (
                <Link key={p.id} to={`/projects/${p.id}`} className="flex items-center gap-3 py-2.5 border-t border-line first:border-0 first:pt-0">
                  <div className="flex-1 min-w-0"><p className="font-medium truncate">{p.project_name}</p><p className="text-muted text-[13px]">{p.current_members} member{p.current_members === 1 ? '' : 's'} · by {p.owner}</p></div>
                  <ArrowRight size={16} className="text-muted" />
                </Link>
              ))}
            </section>
            <section className="card">
              <div className="flex justify-between items-baseline mb-3.5"><h3 className="font-bold text-[17px]">Recent activity</h3><Link to="/notifications" className="link text-[14px]">See all</Link></div>
              {view.notes.length === 0 ? <p className="text-muted text-[14.5px]">Nothing new yet.</p> : view.notes.map((n) => (
                <div key={n.id} className="flex items-start gap-3 py-2.5 border-t border-line first:border-0 first:pt-0">
                  <Bell size={16} className={`mt-1 shrink-0 ${n.is_read ? 'text-muted' : 'text-accent'}`} />
                  <div className="min-w-0"><p className={`truncate ${n.is_read ? 'text-muted' : 'font-medium'}`}>{n.title}</p><p className="text-muted text-[12.5px]">{timeAgo(n.created_at)}</p></div>
                </div>
              ))}
            </section>
          </div>

          {view.openTeams.length > 1 && (
            <Section title="Teams looking for members" to="/hackathons">
              <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
                {view.openTeams.slice(1, 4).map((t) => (
                  <Link key={t.id} to={`/hackathons/${t.hackathon}`} className="card hover:border-[#555] transition-colors">
                    <p className="font-bold text-[18px]">{t.team_name}</p>
                    <p className="text-muted text-[13.5px] mt-0.5">{t.hackathon_obj.title}</p>
                    <p className="text-[13.5px] mt-3 text-accent2 font-medium">{t.hackathon_obj.max_team_size - t.members.length} seat{t.hackathon_obj.max_team_size - t.members.length > 1 ? 's' : ''} open</p>
                  </Link>
                ))}
              </div>
            </Section>
          )}
        </>
      )}
    </div>
  );
}

function DateRow({ to, date, title, meta }) {
  const d = new Date(date);
  return (
    <Link to={to} className="flex gap-3.5 py-2.5 border-t border-line first:border-0 first:pt-0">
      <div className="w-[50px] shrink-0 rounded-xl bg-card2 text-center py-1.5 font-display font-bold text-[20px] leading-[1.05]">{d.getDate()}<span className="block font-sans font-medium text-[12px] text-muted">{d.toLocaleDateString(undefined, { month: 'short' })}</span></div>
      <div className="min-w-0"><p className="font-medium truncate">{title}</p><p className="text-muted text-[13px] truncate">{meta}</p></div>
    </Link>
  );
}

function ProfileSummary({ me, projects, skills }) {
  const p = me.profile || {};
  const line = me.account_type === 'student' ? [p.degree, p.college_name].filter(Boolean).join(', ') : [p.job_title, p.company && p.company !== 'Not currently employed' ? p.company : ''].filter(Boolean).join(' at ');
  return (
    <div>
      <p className="font-semibold">{me.username}</p>
      <p className="text-muted text-[14px] capitalize">{me.account_type}</p>
      <p className="text-[14.5px] mt-2">{line || <span className="text-muted">Profile not filled in yet.</span>}</p>
      <div className="flex gap-6 mt-4 text-[14px]">
        <div><p className="font-display font-bold text-[22px]">{projects}</p><p className="text-muted">Projects</p></div>
        <div><p className="font-display font-bold text-[22px]">{skills}</p><p className="text-muted">Skills</p></div>
      </div>
      <Link to="/profile" className="link text-[14px] inline-block mt-4">View profile</Link>
    </div>
  );
}
