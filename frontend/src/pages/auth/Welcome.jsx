import { ArrowRight, Trophy, Users, FolderKanban } from 'lucide-react';
import Logo from '../../components/layout/Logo';
import Button from '../../components/ui/Button';

const POINTS = [
  { icon: FolderKanban, t: 'Find projects that need you', d: 'Browse real projects and apply for the role that fits your skills.' },
  { icon: Users, t: 'Build a team', d: 'Recruit builders for your idea, or join a team that already has momentum.' },
  { icon: Trophy, t: 'Enter events and hackathons', d: 'Register, form a team and keep every deadline in one calendar.' },
];

export default function Welcome() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="flex items-center justify-between px-5 sm:px-10 h-[72px]">
        <Logo to="/welcome" />
        <Button to="/login" size="sm">Log in</Button>
      </header>
      <main className="flex-1 px-5 sm:px-10 pb-12 flex flex-col justify-center max-w-[1180px] w-full mx-auto">
        <section className="bg-accent text-[#111] rounded-[28px] sm:rounded-[32px] p-7 sm:p-14">
          <h1 className="font-display font-bold text-[44px] sm:text-[84px] leading-[0.98] tracking-[-0.04em] max-w-[12ch]">Where ambition builds.</h1>
          <p className="mt-5 text-[17px] sm:text-[19px] text-[#2a1706] max-w-[48ch]">ROVEX connects students, developers and professionals so you can build projects, join teams and grow real experience together.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Button variant="dark" to="/account-type" className="!h-[50px] !px-7 !text-[16px]">Get started<ArrowRight size={18} /></Button>
            <Button variant="outlineDark" to="/login" className="!h-[50px] !px-7 !text-[16px]">I already have an account</Button>
          </div>
          <p className="mt-6 font-display font-bold text-[15px] tracking-wide">Connect. Collaborate. Create.</p>
        </section>
        <section className="grid sm:grid-cols-3 gap-4 mt-4">
          {POINTS.map(({ icon: Icon, t, d }) => (
            <div key={t} className="card"><Icon className="text-accent" size={22} /><h3 className="font-bold text-[18px] mt-3">{t}</h3><p className="text-muted mt-1.5 text-[14.5px]">{d}</p></div>
          ))}
        </section>
      </main>
    </div>
  );
}
