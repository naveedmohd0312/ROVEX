import { useState } from 'react';
import { Link } from 'react-router-dom';
import { MailCheck } from 'lucide-react';
import AuthShell from '../../components/layout/AuthShell';
import Button from '../../components/ui/Button';
import { Input } from '../../components/ui/Field';
import { authApi } from '../../api/services';
import { errorMessage } from '../../api/errors';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [sent, setSent] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    if (!/^\S+@\S+\.\S+$/.test(email)) { setError('Enter a valid email address.'); return; }
    setBusy(true); setError('');
    try { await authApi.requestPasswordReset(email.trim()); setSent(true); }
    catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };

  if (sent) {
    return (
      <AuthShell title="Check your email">
        <div className="card flex flex-col items-center text-center gap-3 !py-8">
          <MailCheck size={34} className="text-accent" />
          <p>If an account exists for <strong>{email}</strong>, we sent reset instructions.</p>
          <Button variant="primary" to="/reset-password" className="mt-2">I have my reset code</Button>
          <Link to="/login" className="link text-[14px]">Back to log in</Link>
        </div>
      </AuthShell>
    );
  }
  return (
    <AuthShell title="Reset your password" subtitle="Enter your account email and we will send you reset instructions."
      footer={<Link to="/login" className="link">Back to log in</Link>}>
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        {error && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{error}</p>}
        <Input label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <Button variant="primary" type="submit" loading={busy} className="w-full">Send reset instructions</Button>
      </form>
    </AuthShell>
  );
}
