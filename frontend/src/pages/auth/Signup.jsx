import { useEffect, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { CheckCircle2, MailCheck, Pencil } from 'lucide-react';
import AuthShell from '../../components/layout/AuthShell';
import Button from '../../components/ui/Button';
import { Input, PasswordInput } from '../../components/ui/Field';
import { useAuth } from '../../context/AuthContext';
import { authApi } from '../../api/services';
import { errorMessage, fieldErrors } from '../../api/errors';
import { useDebounced } from '../../hooks/useFetch';

export default function Signup() {
  const { accountType } = useAuth();
  const nav = useNavigate();
  const [f, setF] = useState({ username: '', email: '', password: '', password_confirm: '' });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(null);
  const [avail, setAvail] = useState(null); // null | true | false
  const name = useDebounced(f.username.trim(), 400);

  useEffect(() => {
    setAvail(null);
    if (name.length < 3) return undefined;
    let alive = true;
    authApi.checkUsername(name).then((r) => alive && setAvail(r.available)).catch(() => {});
    return () => { alive = false; };
  }, [name]);

  if (!accountType) return <Navigate to="/account-type" replace />;
  const set = (k) => (e) => { setF((s) => ({ ...s, [k]: e.target.value })); setErrors((s) => ({ ...s, [k]: '' })); };

  const validate = () => {
    const e = {};
    if (f.username.trim().length < 3) e.username = 'Use at least 3 characters.';
    if (avail === false) e.username = 'This username is already taken.';
    if (!/^\S+@\S+\.\S+$/.test(f.email)) e.email = 'Enter a valid email address.';
    if (f.password.length < 8) e.password = 'Use at least 8 characters.';
    if (f.password_confirm !== f.password) e.password_confirm = 'Passwords do not match.';
    return e;
  };

  const submit = async (ev) => {
    ev.preventDefault();
    const e = validate();
    setErrors(e); setFormError('');
    if (Object.keys(e).length) return;
    setBusy(true);
    try {
      const res = await authApi.register({ ...f, username: f.username.trim(), email: f.email.trim(), account_type: accountType });
      setDone(res.user);
    } catch (err) {
      const fe = fieldErrors(err);
      setErrors(fe);
      const known = ['username', 'email', 'password', 'password_confirm', 'account_type'];
      const leftover = Object.keys(fe).filter((k) => !known.includes(k));
      if (!Object.keys(fe).length || leftover.length) setFormError(errorMessage(err));
    } finally { setBusy(false); }
  };

  if (done) {
    return (
      <AuthShell title="Check your email">
        <div className="card flex flex-col items-center text-center gap-3 !py-8">
          <MailCheck size={34} className="text-accent" />
          <p>We sent a verification link to <strong>{done.email}</strong>.</p>
          <p className="text-muted text-[14.5px]">Open the link, then log in with your username. You can set up your profile right after.</p>
          <Button variant="primary" className="mt-2" onClick={() => nav('/login', { state: { username: done.username, justRegistered: true } })}>I verified my email, log in</Button>
        </div>
      </AuthShell>
    );
  }

  return (
    <AuthShell title="Create your account" subtitle={null}
      footer={<>Already have an account? <Link to="/login" className="link">Log in</Link></>}>
      <div className="flex items-center justify-between gap-3 mb-5 -mt-3 px-3.5 py-2.5 rounded-xl bg-card border border-line text-[14px]">
        <span>Signing up as a <strong className="capitalize text-accent2">{accountType}</strong></span>
        <Link to="/account-type" className="inline-flex items-center gap-1 text-muted hover:text-ink"><Pencil size={13} />Change</Link>
      </div>
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        {formError && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{formError}</p>}
        <Input label="Username" autoComplete="username" value={f.username} onChange={set('username')} error={errors.username}
          hint={avail === true ? undefined : 'You will log in with this. Letters, numbers and @ . + - _ only.'} />
        {avail === true && !errors.username && <p className="-mt-3 text-[13px] text-ok inline-flex items-center gap-1.5"><CheckCircle2 size={14} />Username is available</p>}
        <Input label="Email" type="email" autoComplete="email" value={f.email} onChange={set('email')} error={errors.email} />
        <PasswordInput label="Password" autoComplete="new-password" value={f.password} onChange={set('password')} error={errors.password} hint="At least 8 characters. Avoid common passwords." />
        <PasswordInput label="Confirm password" autoComplete="new-password" value={f.password_confirm} onChange={set('password_confirm')} error={errors.password_confirm} />
        <Button variant="primary" type="submit" loading={busy} className="w-full mt-1">Create account</Button>
      </form>
    </AuthShell>
  );
}
