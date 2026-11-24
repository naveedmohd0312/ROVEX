import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { KeyRound, LogOut, Mail, ShieldCheck, User } from 'lucide-react';
import { authApi } from '../../api/services';
import { errorMessage } from '../../api/errors';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import Button from '../../components/ui/Button';
import { PageHeader } from '../../components/ui/Feedback';
import { Tabs } from '../../components/ui/Misc';

export default function Settings() {
  const { me, logout, isOrganizer } = useAuth();
  const toast = useToast();
  const nav = useNavigate();
  const [tab, setTab] = useState('account');
  const [busy, setBusy] = useState(false);
  const [sent, setSent] = useState(false);

  const sendReset = async () => {
    setBusy(true);
    try { await authApi.requestPasswordReset(me.email); setSent(true); toast.success('Reset instructions sent to your email.'); }
    catch (e) { toast.error(errorMessage(e)); } finally { setBusy(false); }
  };

  return (
    <div className="max-w-[720px]">
      <PageHeader title="Settings" />
      <Tabs value={tab} onChange={setTab} tabs={[{ value: 'account', label: 'Account' }, { value: 'privacy', label: 'Privacy' }, { value: 'security', label: 'Security' }]} />

      {tab === 'account' && (
        <section className="card flex flex-col gap-4">
          <Row icon={User} label="Username" value={me.username} />
          <Row icon={Mail} label="Email" value={me.email} />
          <Row icon={ShieldCheck} label="Account type" value={`${me.account_type === 'student' ? 'Student' : 'Professional'}${isOrganizer ? ' · Verified organizer' : ''}`} />
          <p className="text-[13.5px] text-muted">Your username, email and account type cannot be changed yet. Edit your details on the <button className="link" onClick={() => nav('/profile/edit')}>profile page</button>.</p>
        </section>
      )}

      {tab === 'privacy' && (
        <section className="card">
          <h2 className="font-bold text-[18px]">Privacy</h2>
          <p className="text-muted mt-2">Your profile is visible to signed-in ROVEX members you work with. Private employment documents are never requested or shown.</p>
          <p className="text-muted mt-3 text-[14px]">Privacy controls are not available yet.</p>
        </section>
      )}

      {tab === 'security' && (
        <div className="flex flex-col gap-4">
          <section className="card">
            <div className="flex items-start gap-3.5"><KeyRound size={20} className="text-accent mt-0.5" />
              <div className="flex-1"><h2 className="font-bold text-[18px]">Change password</h2>
                <p className="text-muted mt-1 text-[14.5px]">We email a reset link to <strong className="text-ink">{me.email}</strong>. Use it to choose a new password.</p>
                {sent && <p className="text-[14px] mt-2 text-ok">Sent. Check your email, then <button className="link" onClick={() => nav('/reset-password')}>enter your reset code</button>.</p>}
                <div className="mt-4"><Button loading={busy} onClick={sendReset}>Email me a reset link</Button></div></div></div>
          </section>
          <section className="card flex items-center justify-between gap-4">
            <div><h2 className="font-bold text-[18px]">Log out</h2><p className="text-muted text-[14.5px]">End your session on this device.</p></div>
            <Button icon={LogOut} onClick={async () => { await logout(); nav('/login', { replace: true }); }}>Log out</Button>
          </section>
        </div>
      )}
    </div>
  );
}

function Row({ icon: Icon, label, value }) {
  return <div className="flex items-center gap-3.5"><Icon size={18} className="text-muted" /><div><p className="text-[13px] text-muted">{label}</p><p className="font-medium">{value}</p></div></div>;
}
