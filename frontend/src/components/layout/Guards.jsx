import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { PageLoader } from '../ui/Feedback';

export const SKIP_SETUP_KEY = 'rovex.skipSetup';

export function profileIsEmpty(me) {
  const p = me?.profile || {};
  if (me?.account_type === 'student') return !p.college_name && !p.degree && !p.department && !p.graduation_year && !p.student_bio;
  return !p.job_title && !p.company && p.years_of_experience == null && !p.professional_bio;
}

const skipped = () => { try { return sessionStorage.getItem(SKIP_SETUP_KEY) === '1'; } catch { return false; } };

export function RequireAuth() {
  const { isAuthenticated, loading } = useAuth();
  const location = useLocation();
  if (loading) return <PageLoader label="Loading your account" />;
  if (!isAuthenticated) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />;
  return <Outlet />;
}

/** New accounts are sent through profile setup once; they can skip it. */
export function RequireSetup() {
  const { me } = useAuth();
  if (profileIsEmpty(me) && !skipped()) return <Navigate to="/setup" replace />;
  return <Outlet />;
}

export function PublicOnly() {
  const { isAuthenticated, loading, me } = useAuth();
  if (loading) return <PageLoader label="Loading" />;
  if (isAuthenticated) return <Navigate to={profileIsEmpty(me) && !skipped() ? '/setup' : '/dashboard'} replace />;
  return <Outlet />;
}

export function HomeRedirect() {
  const { isAuthenticated, loading } = useAuth();
  if (loading) return <PageLoader label="Loading" />;
  return <Navigate to={isAuthenticated ? '/dashboard' : '/welcome'} replace />;
}

export function StaffOnly() {
  const { isStaff } = useAuth();
  if (!isStaff) return <Navigate to="/dashboard" replace />;
  return <Outlet />;
}
