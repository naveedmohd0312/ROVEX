import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { CheckCircle2, Loader2, XCircle } from 'lucide-react';
import AuthShell from '../../components/layout/AuthShell';
import Button from '../../components/ui/Button';
import { authApi } from '../../api/services';
import { errorMessage } from '../../api/errors';

export default function VerifyEmail() {
  const [params] = useSearchParams();
  const [state, setState] = useState({ status: 'loading', message: '' });
  useEffect(() => {
    const uid = params.get('uid'); const token = params.get('token');
    if (!uid || !token) { setState({ status: 'error', message: 'This verification link is incomplete. Open the link from your email again.' }); return; }
    authApi.verifyEmail(uid, token)
      .then((r) => setState({ status: 'ok', message: r.message || 'Email verified.' }))
      .catch((e) => setState({ status: 'error', message: errorMessage(e) }));
  }, [params]);
  return (
    <AuthShell title="Email verification">
      <div className="card flex flex-col items-center text-center gap-3 !py-8">
        {state.status === 'loading' && <><Loader2 className="animate-spin text-accent" size={32} /><p>Verifying your email</p></>}
        {state.status === 'ok' && <><CheckCircle2 className="text-ok" size={34} /><p>{state.message}</p><Button variant="primary" to="/login">Log in</Button></>}
        {state.status === 'error' && <><XCircle className="text-bad" size={34} /><p>{state.message}</p><Button to="/login">Back to log in</Button></>}
      </div>
    </AuthShell>
  );
}
