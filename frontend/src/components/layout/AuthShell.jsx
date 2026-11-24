import { Link } from 'react-router-dom';
import Logo from './Logo';

export default function AuthShell({ title, subtitle, children, footer, wide }) {
  return (
    <div className="min-h-screen grid lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
      <aside className="hidden lg:flex flex-col justify-between bg-accent text-[#111] p-12">
        <Logo to="/welcome" onAccent />
        <div>
          <h2 className="font-display font-bold text-[56px] leading-[1] tracking-[-0.035em] max-w-[11ch]">Where ambition builds.</h2>
          <p className="mt-5 text-[#2a1706] text-[17px] max-w-[34ch]">Find teammates, join projects, enter hackathons and build the experience that gets you hired.</p>
        </div>
        <p className="text-[#2a1706] text-sm">Connect. Collaborate. Create.</p>
      </aside>
      <main className="flex flex-col px-5 sm:px-10 py-8">
        <div className="lg:hidden mb-8"><Logo to="/welcome" /></div>
        <div className={`m-auto w-full ${wide ? 'max-w-[560px]' : 'max-w-[420px]'}`}>
          <h1 className="page-title">{title}</h1>
          {subtitle && <p className="text-muted mt-2 mb-7">{subtitle}</p>}
          {!subtitle && <div className="mb-7" />}
          {children}
          {footer && <div className="mt-6 text-center text-[14.5px] text-muted">{footer}</div>}
        </div>
        <p className="text-center text-[12.5px] text-[#71717a] mt-8"><Link to="/welcome" className="hover:text-ink">ROVEX</Link> · Where Ambition Builds</p>
      </main>
    </div>
  );
}
