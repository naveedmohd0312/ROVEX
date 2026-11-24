import { useEffect, useRef, useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { Bell, Briefcase, Calendar, CalendarDays, FolderKanban, LayoutDashboard, LogOut, Plus, Search, Settings, ShieldCheck, Trophy, User, Building2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { notificationsApi } from '../../api/services';
import Logo from './Logo';
import { Avatar } from '../ui/Misc';

const NAV = [
  { to: '/dashboard', label: 'Dashboard', short: 'Home', icon: LayoutDashboard },
  { to: '/projects', label: 'Projects', short: 'Projects', icon: FolderKanban },
  { to: '/events', label: 'Events', short: 'Events', icon: CalendarDays },
  { to: '/hackathons', label: 'Hackathons', short: 'Hackathons', icon: Trophy },
  { to: '/workspace', label: 'My Workspace', short: 'Workspace', icon: Briefcase },
  { to: '/calendar', label: 'Calendar', short: 'Calendar', icon: Calendar },
];

function Sidebar() {
  return (
    <aside className="hidden lg:flex flex-col w-[248px] shrink-0 bg-bg2 border-r border-line px-3.5 py-[22px] sticky top-0 h-screen">
      <div className="px-2.5 pb-6"><Logo to="/dashboard" /></div>
      <nav aria-label="Main" className="flex flex-col gap-0.5">
        {NAV.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to}
            className={({ isActive }) => `group flex items-center gap-3 px-3 py-[11px] rounded-xl font-medium transition-colors ${isActive ? 'bg-card text-ink shadow-[inset_3px_0_0_#FF7A18]' : 'text-muted hover:bg-[#222] hover:text-ink'}`}>
            {({ isActive }) => (<><Icon size={18} className={isActive ? 'text-accent' : ''} />{label}</>)}
          </NavLink>
        ))}
      </nav>
      <div className="flex-1" />
      <Link to="/projects/new" className="btn btn-primary w-full"><Plus size={18} />New project</Link>
    </aside>
  );
}

function MobileNav() {
  return (
    <nav aria-label="Main" className="lg:hidden fixed bottom-0 inset-x-0 z-40 bg-[#191919]/95 backdrop-blur border-t border-line px-1 pt-2 pb-[max(8px,env(safe-area-inset-bottom))] flex justify-around">
      {NAV.map(({ to, short, icon: Icon }) => (
        <NavLink key={to} to={to} className={({ isActive }) => `flex flex-col items-center gap-0.5 min-w-[52px] py-1 text-[11px] font-medium ${isActive ? 'text-accent' : 'text-muted'}`}>
          <Icon size={20} />{short}
        </NavLink>
      ))}
    </nav>
  );
}

function SearchBox() {
  const nav = useNavigate();
  const [q, setQ] = useState('');
  const submit = (e) => { e.preventDefault(); nav(`/projects${q.trim() ? `?search=${encodeURIComponent(q.trim())}` : ''}`); };
  return (
    <form onSubmit={submit} role="search" className="flex-1 max-w-[460px]">
      <label className="flex items-center gap-2.5 h-[42px] px-3.5 bg-card border border-line rounded-xl text-muted focus-within:border-accent2">
        <Search size={17} className="shrink-0" />
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search projects, skills, technologies" aria-label="Search projects"
          className="bg-transparent outline-none flex-1 text-ink placeholder:text-muted text-[14.5px] min-w-0" />
      </label>
    </form>
  );
}

function UserMenu() {
  const { me, logout, isStaff, isOrganizer } = useAuth();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const nav = useNavigate();
  useEffect(() => {
    const close = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    const esc = (e) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('mousedown', close); document.addEventListener('keydown', esc);
    return () => { document.removeEventListener('mousedown', close); document.removeEventListener('keydown', esc); };
  }, []);
  const go = (to) => { setOpen(false); nav(to); };
  const Item = ({ icon: Icon, children, onClick }) => (
    <button role="menuitem" onClick={onClick} className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left hover:bg-card2 text-[14.5px]"><Icon size={17} className="text-muted" />{children}</button>
  );
  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen((o) => !o)} aria-haspopup="menu" aria-expanded={open} aria-label="Your account" className="rounded-full"><Avatar name={me?.username} me /></button>
      {open && (
        <div role="menu" className="absolute right-0 mt-2 w-[250px] bg-card border border-line rounded-2xl p-2 shadow-2xl z-50">
          <div className="px-3 py-2.5 border-b border-line mb-1">
            <p className="font-semibold truncate">{me?.username}</p>
            <p className="text-muted text-[13px] truncate">{me?.email}</p>
            <p className="text-[12px] text-accent2 mt-1 capitalize">{me?.account_type}{isOrganizer ? ' · Verified organizer' : ''}</p>
          </div>
          <Item icon={User} onClick={() => go('/profile')}>My profile</Item>
          {me?.account_type === 'professional' && <Item icon={Building2} onClick={() => go('/organizer')}>Organizer hub</Item>}
          {isStaff && <Item icon={ShieldCheck} onClick={() => go('/admin/organizers')}>Organizer approvals</Item>}
          <Item icon={Settings} onClick={() => go('/settings')}>Settings</Item>
          <Item icon={LogOut} onClick={async () => { setOpen(false); await logout(); nav('/login', { replace: true }); }}>Log out</Item>
        </div>
      )}
    </div>
  );
}

function Bell_() {
  const [count, setCount] = useState(0);
  const loc = useLocation();
  useEffect(() => {
    let alive = true;
    const load = () => notificationsApi.unreadCount().then((r) => alive && setCount(r.unread_count || 0)).catch(() => {});
    load();
    const t = setInterval(load, 60000);
    const onChange = () => load();
    window.addEventListener('rovex:notifications', onChange);
    return () => { alive = false; clearInterval(t); window.removeEventListener('rovex:notifications', onChange); };
  }, [loc.pathname]);
  return (
    <Link to="/notifications" aria-label={count ? `Notifications, ${count} unread` : 'Notifications'}
      className="relative h-10 w-10 grid place-items-center rounded-xl border border-line bg-card hover:bg-card2">
      <Bell size={19} />
      {count > 0 && <span className="absolute -top-1.5 -right-1.5 min-w-[20px] h-5 px-1 rounded-full bg-accent text-[#111] text-[12px] font-bold grid place-items-center border-2 border-bg">{count > 99 ? '99+' : count}</span>}
    </Link>
  );
}

export default function AppLayout() {
  const loc = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [loc.pathname]);
  return (
    <div className="min-h-screen flex">
      <Sidebar />
      <div className="flex-1 min-w-0">
        <header className="sticky top-0 z-30 flex items-center gap-3.5 h-[60px] lg:h-[72px] px-4 lg:px-10 bg-bg/90 backdrop-blur border-b border-line">
          <div className="lg:hidden"><Logo to="/dashboard" size={30} /></div>
          <div className="hidden sm:flex flex-1"><SearchBox /></div>
          <div className="flex-1 sm:hidden" />
          <Bell_ />
          <UserMenu />
        </header>
        <main className="max-w-[1180px] px-4 lg:px-10 pt-6 lg:pt-[34px] pb-28 lg:pb-16"><Outlet /></main>
      </div>
      <MobileNav />
    </div>
  );
}
