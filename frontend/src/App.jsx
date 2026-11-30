import { lazy, Suspense } from 'react';
import { Route, Routes } from 'react-router-dom';
import AppLayout from './components/layout/AppLayout';
import { HomeRedirect, PublicOnly, RequireAuth, RequireSetup, StaffOnly } from './components/layout/Guards';
import { PageLoader } from './components/ui/Feedback';

const Welcome = lazy(() => import('./pages/auth/Welcome'));
const AccountType = lazy(() => import('./pages/auth/AccountType'));
const Signup = lazy(() => import('./pages/auth/Signup'));
const Login = lazy(() => import('./pages/auth/Login'));
const ForgotPassword = lazy(() => import('./pages/auth/ForgotPassword'));
const ResetPassword = lazy(() => import('./pages/auth/ResetPassword'));
const VerifyEmail = lazy(() => import('./pages/auth/VerifyEmail'));
const ProfileSetup = lazy(() => import('./pages/auth/ProfileSetup'));

const Dashboard = lazy(() => import('./pages/app/Dashboard'));
const Projects = lazy(() => import('./pages/app/Projects'));
const ProjectForm = lazy(() => import('./pages/app/ProjectForm'));
const ProjectDetail = lazy(() => import('./pages/app/ProjectDetail'));
const Listing = lazy(() => import('./pages/app/Listing'));
const EventDetail = lazy(() => import('./pages/app/EventDetail'));
const HackathonDetail = lazy(() => import('./pages/app/HackathonDetail'));
const ScheduleForm = lazy(() => import('./pages/app/ScheduleForm'));
const Workspace = lazy(() => import('./pages/app/Workspace'));
const Calendar = lazy(() => import('./pages/app/Calendar'));
const Notifications = lazy(() => import('./pages/app/Notifications'));
const Profile = lazy(() => import('./pages/app/Profile'));
const EditProfile = lazy(() => import('./pages/app/EditProfile'));
const Settings = lazy(() => import('./pages/app/Settings'));
const OrganizerHub = lazy(() => import('./pages/app/OrganizerHub'));
const AdminOrganizers = lazy(() => import('./pages/app/AdminOrganizers'));
const NotFound = lazy(() => import('./pages/NotFound'));

export default function App() {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
      {/* Splash/Welcome -> Account type -> Sign up or Log in */}
      <Route element={<PublicOnly />}>
        <Route path="/welcome" element={<Welcome />} />
        <Route path="/account-type" element={<AccountType />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/login" element={<Login />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
      </Route>
      <Route path="/reset-password" element={<ResetPassword />} />
      <Route path="/verify-email" element={<VerifyEmail />} />

      <Route element={<RequireAuth />}>
        <Route path="/setup" element={<ProfileSetup />} />
        <Route element={<RequireSetup />}>
          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/projects" element={<Projects />} />
            <Route path="/projects/new" element={<ProjectForm />} />
            <Route path="/projects/:id" element={<ProjectDetail />} />
            <Route path="/projects/:id/edit" element={<ProjectForm />} />
            <Route path="/events" element={<Listing kind="event" />} />
            <Route path="/events/new" element={<ScheduleForm kind="event" />} />
            <Route path="/events/:id" element={<EventDetail />} />
            <Route path="/events/:id/edit" element={<ScheduleForm kind="event" />} />
            <Route path="/hackathons" element={<Listing kind="hackathon" />} />
            <Route path="/hackathons/new" element={<ScheduleForm kind="hackathon" />} />
            <Route path="/hackathons/:id" element={<HackathonDetail />} />
            <Route path="/hackathons/:id/edit" element={<ScheduleForm kind="hackathon" />} />
            <Route path="/workspace" element={<Workspace />} />
            <Route path="/calendar" element={<Calendar />} />
            <Route path="/notifications" element={<Notifications />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/profile/edit" element={<EditProfile />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/organizer" element={<OrganizerHub />} />
            <Route element={<StaffOnly />}><Route path="/admin/organizers" element={<AdminOrganizers />} /></Route>
          </Route>
        </Route>
      </Route>

      <Route path="/" element={<HomeRedirect />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
    </Suspense>
  );
}
