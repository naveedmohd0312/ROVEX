import { Link, useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import ProfileForm from '../../components/profile/ProfileForm';
import { PageHeader } from '../../components/ui/Feedback';
import { useToast } from '../../context/ToastContext';

export default function EditProfile() {
  const nav = useNavigate();
  const toast = useToast();
  return (
    <div className="max-w-[760px]">
      <PageHeader title="Edit profile" back={<Link to="/profile" className="inline-flex items-center gap-1.5 text-muted hover:text-ink text-[14px] mb-3"><ArrowLeft size={15} />Profile</Link>} />
      <ProfileForm onSaved={() => { toast.success('Profile updated.'); nav('/profile'); }} onCancel={() => nav('/profile')} />
    </div>
  );
}
