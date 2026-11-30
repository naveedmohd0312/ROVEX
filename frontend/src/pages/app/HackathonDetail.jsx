import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Check, Clock, ExternalLink, MapPin, Pencil, Plus, Trash2, Trophy, UserMinus, Users, Video, X } from 'lucide-react';
import { hackathonsApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAction, useFetch } from '../../hooks/useFetch';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Async } from '../../components/ui/Feedback';
import Button from '../../components/ui/Button';
import Status from '../../components/ui/Status';
import Modal, { ConfirmModal } from '../../components/ui/Modal';
import { Input, Textarea } from '../../components/ui/Field';
import { Avatar, Meta, SeatDots, Tabs } from '../../components/ui/Misc';
import { fmtDate, fmtDateTime, fmtRange, isPast, timeAgo } from '../../lib/format';

export default function HackathonDetail() {
  const { id } = useParams();
  const { me, approvedClubs } = useAuth();
  const toast = useToast();
  const nav = useNavigate();
  const [busy, run] = useAction();
  const [tab, setTab] = useState('teams');
  const [teamModal, setTeamModal] = useState(false);
  const [joinFor, setJoinFor] = useState(null);
  const [del, setDel] = useState(false);

  const { data, loading, error, reload } = useFetch(async () => {
    const [hackathon, teams, regs, myReqs] = await Promise.all([
      hackathonsApi.get(id),
      hackathonsApi.teams(id).catch(() => []),
      hackathonsApi.myRegistrations().catch(() => []),
      hackathonsApi.myJoinRequests().catch(() => []),
    ]);
    const myTeam = teams.find((t) => t.members.some((m) => m.user === me.id));
    const isOrganizer = approvedClubs.some((c) => c.id === hackathon.organizer_verification);
    const [teamRequests, allRegs] = await Promise.all([
      myTeam && myTeam.created_by === me.id ? hackathonsApi.teamJoinRequests(myTeam.id).catch(() => []) : Promise.resolve([]),
      isOrganizer ? hackathonsApi.registrations(id).catch(() => []) : Promise.resolve([]),
    ]);
    const myRegs = regs.filter((r) => r.hackathon === Number(id));
    return { hackathon, teams, myTeam, teamRequests, myReqs, isOrganizer, allRegs,
      individual: myRegs.find((r) => r.user === me.id && !r.team && r.status === 'registered'),
      teamReg: myTeam ? myRegs.find((r) => r.team === myTeam.id) : null };
  }, [id]);

  const act = (fn, ok) => run(async () => { try { await fn(); if (ok) toast.success(ok); await reload(); } catch (e) { toast.error(errorMessage(e)); } });

  return (
    <Async loading={loading && !data} error={error} onRetry={reload}>
      {data && (() => {
        const { hackathon: h, teams, myTeam, teamRequests, myReqs, isOrganizer, allRegs, individual, teamReg } = data;
        const open = h.status === 'upcoming' && !isPast(h.registration_deadline);
        const isCreator = myTeam?.created_by === me.id;
        const regActive = teamReg?.status === 'registered';
        const pendingReqs = teamRequests.filter((r) => r.status === 'pending');
        const tabs = [{ value: 'teams', label: 'Teams', count: teams.length }, { value: 'about', label: 'About' }];
        if (isOrganizer) tabs.push({ value: 'registrations', label: 'Registrations', count: allRegs.filter((r) => r.status === 'registered').length });

        return (
          <div>
            <Link to="/hackathons" className="inline-flex items-center gap-1.5 text-muted hover:text-ink text-[14px] mb-3"><ArrowLeft size={15} />Hackathons</Link>
            <div className="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-6">
              <div className="min-w-0"><div className="mb-2"><Status value={h.status} /></div><h1 className="page-title break-words">{h.title}</h1>
                <p className="text-muted mt-1.5">{h.theme ? `${h.theme} · ` : ''}Organized by {h.club_name}</p></div>
              <div className="flex flex-wrap gap-2.5 shrink-0">
                {isOrganizer && <><Button icon={Pencil} to={`/hackathons/${h.id}/edit`}>Edit</Button><Button variant="danger" icon={Trash2} onClick={() => setDel(true)}>Delete</Button></>}
                {!isOrganizer && !myTeam && (individual
                  ? <Button variant="danger" loading={busy} onClick={() => act(() => hackathonsApi.cancelRegistration(individual.id), 'Registration cancelled.')}>Cancel registration</Button>
                  : <Button variant="primary" disabled={!open} loading={busy} onClick={() => act(() => hackathonsApi.registerIndividual(h.id), 'You are registered as an individual.')}>{open ? 'Register as an individual' : 'Registration closed'}</Button>)}
                {!isOrganizer && !myTeam && !individual && open && <Button icon={Plus} onClick={() => setTeamModal(true)}>Create a team</Button>}
              </div>
            </div>

            <section className="card flex flex-wrap gap-x-6 gap-y-2.5 mb-5">
              <Meta icon={Clock}>{fmtRange(h.start_date, h.end_date)}</Meta>
              <Meta icon={h.is_online ? Video : MapPin}>{h.is_online ? 'Online' : h.location || 'Location to be announced'}</Meta>
              <Meta icon={Users}>Teams of {h.min_team_size} to {h.max_team_size}</Meta>
              {h.registration_deadline && <Meta icon={Clock}>{isPast(h.registration_deadline) ? 'Registration closed' : `Register by ${fmtDateTime(h.registration_deadline)}`}</Meta>}
              {h.is_online && h.online_url && (individual || regActive || isOrganizer) && <a href={h.online_url} target="_blank" rel="noreferrer" className="link inline-flex items-center gap-1.5"><ExternalLink size={15} />Join link</a>}
            </section>

            {individual && <p className="mb-5 flex items-center gap-2.5">Your registration: <Status value="registered" /> as an individual</p>}

            {myTeam && (
              <section className="card !border-accent mb-5">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div><p className="text-[13px] text-muted">Your team</p><h2 className="font-display font-bold text-[22px]">{myTeam.team_name}</h2>
                    <p className="mt-1 flex items-center gap-2.5 text-[14px]">{teamReg ? <><Status value={teamReg.status} />{regActive ? 'Team is registered' : 'Team registration was cancelled'}</> : <span className="text-muted">Not registered yet</span>}</p></div>
                  <div className="flex flex-wrap gap-2.5">
                    {isCreator && !regActive && <Button variant="primary" loading={busy} disabled={!open} onClick={() => act(() => hackathonsApi.registerTeam(myTeam.id), 'Your team is registered.')}>Register team</Button>}
                    {!isCreator && <Button variant="danger" loading={busy} onClick={() => act(() => hackathonsApi.leaveTeam(myTeam.id), 'You left the team.')}>Leave team</Button>}
                  </div>
                </div>
                {isCreator && !regActive && myTeam.members.length < h.min_team_size && <p className="text-[13.5px] text-muted mt-3">You need at least {h.min_team_size} members before the team can register.</p>}
              </section>
            )}

            <Tabs tabs={tabs} value={tab} onChange={setTab} />

            {tab === 'about' && <section className="card"><h2 className="font-bold text-[18px] mb-2">About this hackathon</h2><p className="whitespace-pre-line text-[#e4e4e7]">{h.description}</p></section>}

            {tab === 'teams' && (
              <div className="flex flex-col gap-4">
                {isCreator && pendingReqs.length > 0 && (
                  <section className="card"><h3 className="font-bold text-[17px] mb-3">Join requests for {myTeam.team_name}</h3>
                    {pendingReqs.map((r) => (
                      <div key={r.id} className="flex flex-col sm:flex-row sm:items-center gap-3 py-2.5 border-t border-line first:border-0 first:pt-0">
                        <Avatar name={r.applicant_username} /><div className="flex-1 min-w-0"><p className="font-medium">{r.applicant_username}</p>{r.message && <p className="text-muted text-[14px]">{r.message}</p>}<p className="text-[12.5px] text-muted">{timeAgo(r.created_at)}</p></div>
                        <div className="flex gap-2"><Button size="sm" variant="primary" icon={Check} disabled={busy} onClick={() => act(() => hackathonsApi.reviewJoinRequest(r.id, 'accepted'), 'Request accepted.')}>Accept</Button><Button size="sm" icon={X} disabled={busy} onClick={() => act(() => hackathonsApi.reviewJoinRequest(r.id, 'rejected'), 'Request rejected.')}>Reject</Button></div>
                      </div>
                    ))}
                  </section>
                )}
                {teams.length === 0 && <div className="border border-dashed border-line rounded-[20px] p-10 text-center"><Trophy className="mx-auto text-muted" size={28} /><p className="font-display font-bold text-[17px] mt-2">No teams yet</p><p className="text-muted text-[14.5px]">{open && !myTeam ? 'Create the first team.' : 'Teams will appear here.'}</p></div>}
                <div className="grid md:grid-cols-2 gap-4">
                  {teams.map((t) => {
                    const mine = myTeam?.id === t.id;
                    const req = myReqs.find((r) => r.team === t.id);
                    const full = t.members.length >= h.max_team_size;
                    return (
                      <div key={t.id} className={`card flex flex-col gap-3 ${mine ? '!border-accent' : ''}`}>
                        <div className="flex items-start justify-between gap-2"><div><h3 className="font-bold text-[19px]">{t.team_name}</h3><p className="text-muted text-[13px]">Created by {t.creator_username}</p></div>{full && <Status value="team_full" />}</div>
                        <SeatDots filled={t.members.length} total={h.max_team_size} />
                        <ul className="flex flex-col gap-1.5">
                          {t.members.map((m) => (
                            <li key={m.id} className="flex items-center gap-2.5"><Avatar name={m.username} size={30} /><span className="flex-1 truncate">{m.username}{m.user === t.created_by && <span className="text-muted text-[12.5px]"> · creator</span>}</span>
                              {mine && isCreator && m.user !== me.id && open && <button aria-label={`Remove ${m.username}`} disabled={busy} onClick={() => act(() => hackathonsApi.removeMember(t.id, m.user), `${m.username} was removed.`)} className="text-muted hover:text-bad h-8 w-8 grid place-items-center"><UserMinus size={16} /></button>}
                            </li>
                          ))}
                        </ul>
                        {!myTeam && !individual && !isOrganizer && (
                          <div className="mt-auto pt-1">
                            {req?.status === 'pending' ? <div className="flex items-center gap-2.5"><Status value="pending" /><Button size="sm" disabled={busy} onClick={() => act(() => hackathonsApi.withdrawJoinRequest(req.id), 'Request withdrawn.')}>Withdraw</Button></div>
                              : req?.status === 'accepted' ? <Status value="accepted" />
                              : <Button size="sm" variant="primary" disabled={!open || full} onClick={() => setJoinFor(t)}>{req?.status === 'rejected' ? 'Ask again' : full ? 'Team full' : 'Ask to join'}</Button>}
                            {req?.status === 'rejected' && <p className="text-[12.5px] text-muted mt-1.5">Your last request was rejected.</p>}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {tab === 'registrations' && isOrganizer && (
              <section className="card">
                {allRegs.length === 0 ? <p className="text-muted">No registrations yet.</p> : allRegs.map((r) => (
                  <div key={r.id} className="py-3 border-t border-line first:border-0 first:pt-0">
                    <div className="flex items-center gap-3"><Avatar name={r.team_name || r.username} /><div className="flex-1 min-w-0"><p className="font-medium">{r.team_name ? `Team ${r.team_name}` : r.username}</p><p className="text-muted text-[13px]">{r.team_name ? `${r.team_members?.length || 0} members` : 'Individual'} · {fmtDate(r.registered_at)}</p></div><Status value={r.status} /></div>
                    {r.team_members?.length > 0 && <p className="text-muted text-[13px] mt-1.5 pl-[48px]">{r.team_members.map((m) => m.username).join(', ')}</p>}
                  </div>
                ))}
              </section>
            )}

            <TeamModal open={teamModal} onClose={() => setTeamModal(false)} onSubmit={(name) => act(async () => { await hackathonsApi.createTeam(h.id, { team_name: name }); setTeamModal(false); }, 'Team created.')} busy={busy} />
            <JoinModal team={joinFor} onClose={() => setJoinFor(null)} busy={busy}
              onSubmit={(message) => act(async () => { await hackathonsApi.requestToJoin(joinFor.id, { message }); setJoinFor(null); }, 'Request sent.')} />
            <ConfirmModal open={del} danger title="Delete this hackathon?" text="All teams and registrations will be removed. This cannot be undone." confirmLabel="Delete hackathon" loading={busy} onClose={() => setDel(false)}
              onConfirm={() => run(async () => { try { await hackathonsApi.remove(h.id); toast.success('Hackathon deleted.'); nav('/hackathons', { replace: true }); } catch (e) { toast.error(errorMessage(e)); setDel(false); } })} />
          </div>
        );
      })()}
    </Async>
  );
}

function TeamModal({ open, onClose, onSubmit, busy }) {
  const [name, setName] = useState('');
  const [err, setErr] = useState('');
  const go = () => { if (!name.trim()) { setErr('Give your team a name.'); return; } onSubmit(name.trim()); };
  return (
    <Modal open={open} onClose={onClose} title="Create a team" footer={<><Button onClick={onClose} disabled={busy}>Cancel</Button><Button variant="primary" loading={busy} onClick={go}>Create team</Button></>}>
      <Input label="Team name" value={name} onChange={(e) => { setName(e.target.value); setErr(''); }} error={err} maxLength={100} />
      <p className="text-muted text-[13.5px] mt-3">You become the team creator. You review join requests and register the team.</p>
    </Modal>
  );
}

function JoinModal({ team, onClose, onSubmit, busy }) {
  const [message, setMessage] = useState('');
  return (
    <Modal open={!!team} onClose={onClose} title={team ? `Ask to join ${team.team_name}` : ''} footer={<><Button onClick={onClose} disabled={busy}>Cancel</Button><Button variant="primary" loading={busy} onClick={() => onSubmit(message.trim())}>Send request</Button></>}>
      <Textarea label="Message to the team" optional rows={4} placeholder="What can you bring to the team?" value={message} onChange={(e) => setMessage(e.target.value)} />
    </Modal>
  );
}
