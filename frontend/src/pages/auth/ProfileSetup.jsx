import { useNavigate } from 'react-router-dom';
import AuthShell from '../../components/layout/AuthShell';
import ProfileForm from '../../components/profile/ProfileForm';
import Button from '../../components/ui/Button';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { SKIP_SETUP_KEY } from '../../components/layout/Guards';

export default function ProfileSetup() {
  const { me } = useAuth();
  const nav = useNavigate();
  const toast = useToast();
  const skip = () => { try { sessionStorage.setItem(SKIP_SETUP_KEY, '1'); } catch { /* storage blocked */ } nav('/dashboard', { replace: true }); };
  return (
    <AuthShell wide title="Set up your profile"
      subtitle={me.account_type === 'student' ? 'Tell project owners where you study and what you can build.' : 'Tell students and teams about your experience.'}>
      <ProfileForm submitLabel="Save and continue"
        onSaved={() => { toast.success('Profile saved.'); nav('/dashboard', { replace: true }); }}
        secondary={<Button onClick={skip}>Skip for now</Button>} />
    </AuthShell>
  );
}
