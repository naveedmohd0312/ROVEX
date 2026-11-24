import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { MailCheck } from 'lucide-react';
import AuthShell from '../../components/layout/AuthShell';
import Button from '../../components/ui/Button';
import { Input, PasswordInput } from '../../components/ui/Field';
import { useAuth } from '../../context/AuthContext';
import { errorMessage } from '../../api/errors';

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [username, setUsername] = useState(loc.state?.username || '');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    if (!username.trim() || !password) { setError('Enter your username and password.'); return; }
    setBusy(true); setError('');
    try {
      await login(username.trim(), password);
      nav(loc.state?.from || '/dashboard', { replace: true });
    } catch (err) {
      setError(errorMessage(err, 'Could not log in.'));
    } finally { setBusy(false); }
  };

  return (
    <AuthShell title="Welcome back" subtitle="Log in with your username and password."
      footer={<>New to ROVEX? <Link to="/account-type" className="link">Create an account</Link></>}>
      {loc.state?.justRegistered && (
        <p className="mb-4 flex gap-2.5 items-start text-[14px] rounded-xl bg-card border border-line px-3.5 py-3"><MailCheck size={18} className="text-accent mt-0.5 shrink-0" />Log in once you have opened the link in your verification email.</p>
      )}
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        {error && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{error}</p>}
        <Input label="Username" autoComplete="username" value={username} onChange={(e) => setUsername(e.target.value)} />
        <PasswordInput label="Password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <div className="text-right -mt-1"><Link to="/forgot-password" className="link text-[14px]">Forgot password?</Link></div>
        <Button variant="primary" type="submit" loading={busy} className="w-full">Log in</Button>
      </form>
    </AuthShell>
  );
}
