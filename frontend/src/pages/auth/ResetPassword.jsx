import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import AuthShell from '../../components/layout/AuthShell';
import Button from '../../components/ui/Button';
import { Input, PasswordInput } from '../../components/ui/Field';
import { authApi } from '../../api/services';
import { errorMessage, fieldErrors } from '../../api/errors';
import { useToast } from '../../context/ToastContext';

export default function ResetPassword() {
  const [params] = useSearchParams();
  const nav = useNavigate();
  const toast = useToast();
  const [f, setF] = useState({ uid: params.get('uid') || '', token: params.get('token') || '', new_password: '', confirm_password: '' });
  const [errors, setErrors] = useState({});
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => { setF((s) => ({ ...s, [k]: e.target.value })); setErrors((s) => ({ ...s, [k]: '' })); };
  const prefilled = !!(params.get('uid') && params.get('token'));

  const submit = async (e) => {
    e.preventDefault();
    const v = {};
    if (!f.uid.trim()) v.uid = 'Enter the code from your email.';
    if (!f.token.trim()) v.token = 'Enter the token from your email.';
    if (f.new_password.length < 8) v.new_password = 'Use at least 8 characters.';
    if (f.confirm_password !== f.new_password) v.confirm_password = 'Passwords do not match.';
    setErrors(v); setError('');
    if (Object.keys(v).length) return;
    setBusy(true);
    try {
      await authApi.confirmPasswordReset({ ...f, uid: f.uid.trim(), token: f.token.trim() });
      toast.success('Password updated. Log in with your new password.');
      nav('/login', { replace: true });
    } catch (err) {
      const fe = fieldErrors(err); setErrors(fe);
      if (!Object.keys(fe).length) setError(errorMessage(err));
    } finally { setBusy(false); }
  };

  return (
    <AuthShell title="Choose a new password" subtitle={prefilled ? 'Enter your new password below.' : 'Copy the uid and token from the reset email.'}
      footer={<Link to="/login" className="link">Back to log in</Link>}>
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        {error && <p className="text-[14px] text-bad bg-[#241010] border border-[#5a2424] rounded-xl px-3.5 py-2.5" role="alert">{error}</p>}
        {!prefilled && (<>
          <Input label="uid" value={f.uid} onChange={set('uid')} error={errors.uid} />
          <Input label="Token" value={f.token} onChange={set('token')} error={errors.token} />
        </>)}
        <PasswordInput label="New password" autoComplete="new-password" value={f.new_password} onChange={set('new_password')} error={errors.new_password} />
        <PasswordInput label="Confirm new password" autoComplete="new-password" value={f.confirm_password} onChange={set('confirm_password')} error={errors.confirm_password} />
        <Button variant="primary" type="submit" loading={busy} className="w-full">Update password</Button>
      </form>
    </AuthShell>
  );
}
