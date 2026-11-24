import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Briefcase, GraduationCap } from 'lucide-react';
import AuthShell from '../../components/layout/AuthShell';
import { useAuth } from '../../context/AuthContext';

const OPTIONS = [
  { value: 'student', icon: GraduationCap, title: 'Student', text: 'Find projects and teammates, join hackathons and build a portfolio while you study.' },
  { value: 'professional', icon: Briefcase, title: 'Professional', text: 'Recruit contributors, mentor students, share your experience and run projects or events.' },
];

export default function AccountType() {
  const { accountType, setAccountType } = useAuth();
  const nav = useNavigate();
  const choose = (value) => { setAccountType(value); nav('/signup'); };
  return (
    <AuthShell title="How will you use ROVEX?" subtitle="Pick the account that describes you. You can't change this later.">
      <div className="flex flex-col gap-3.5" role="radiogroup" aria-label="Account type">
        {OPTIONS.map(({ value, icon: Icon, title, text }) => (
          <button key={value} role="radio" aria-checked={accountType === value} onClick={() => choose(value)}
            className={`text-left card !p-5 flex gap-4 items-start transition-colors hover:border-accent2 ${accountType === value ? '!border-accent' : ''}`}>
            <span className="h-11 w-11 rounded-xl bg-card2 grid place-items-center text-accent shrink-0"><Icon size={22} /></span>
            <span className="flex-1">
              <span className="block font-display font-bold text-[19px]">{title}</span>
              <span className="block text-muted text-[14.5px] mt-0.5">{text}</span>
            </span>
            <ArrowRight size={18} className="text-muted mt-1" />
          </button>
        ))}
      </div>
      <p className="mt-6 text-center text-[14.5px] text-muted">Already have an account? <Link to="/login" className="link">Log in</Link></p>
    </AuthShell>
  );
}
