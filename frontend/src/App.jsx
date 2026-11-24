import { Route, Routes } from 'react-router-dom';
import AppLayout from './components/layout/AppLayout';
import { HomeRedirect, PublicOnly, RequireAuth, RequireSetup, StaffOnly } from './components/layout/Guards';

import Welcome from './pages/auth/Welcome';
import AccountType from './pages/auth/AccountType';
import Signup from './pages/auth/Signup';
import Login from './pages/auth/Login';
import ForgotPassword from './pages/auth/ForgotPassword';
import ResetPassword from './pages/auth/ResetPassword';
import VerifyEmail from './pages/auth/VerifyEmail';
import ProfileSetup from './pages/auth/ProfileSetup';

import Dashboard from './pages/app/Dashboard';
import Projects from './pages/app/Projects';
import ProjectForm from './pages/app/ProjectForm';
import ProjectDetail from './pages/app/ProjectDetail';
import Listing from './pages/app/Listing';
import EventDetail from './pages/app/EventDetail';
import HackathonDetail from './pages/app/HackathonDetail';
import ScheduleForm from './pages/app/ScheduleForm';
import Workspace from './pages/app/Workspace';
import Calendar from './pages/app/Calendar';
import Notifications from './pages/app/Notifications';
import Profile from './pages/app/Profile';
import EditProfile from './pages/app/EditProfile';
import Settings from './pages/app/Settings';
import OrganizerHub from './pages/app/OrganizerHub';
import AdminOrganizers from './pages/app/AdminOrganizers';
import NotFound from './pages/NotFound';

export default function App() {
  return (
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
  );
}
