# ROVEX Web (frontend only)

React + Vite + Tailwind + React Router + Context API + Axios. It talks to your existing Django backend. Nothing in this folder changes the backend or the database.

## Run it on Windows

1. Start your Django backend as usual (it must listen on http://127.0.0.1:8000).
2. In this folder:
   ```
   npm install
   npm run dev
   ```
3. Open http://localhost:5173

`.env` already points the app at `/api`, and the Vite dev server forwards `/api` to Django. That is why there is no CORS error in development. If Django runs on another port, change `VITE_PROXY_TARGET` in `.env`.

## Production

Set `VITE_API_BASE_URL` to your full backend URL (for example `https://api.example.com/api`) and run `npm run build`. In production the browser calls the backend directly, so the backend needs CORS (see BACKEND_GAPS.md, item 1).

## Folder map

```
src/api/        client.js (token + 401 handling), services.js (every endpoint), errors.js
src/context/    AuthContext (token, user, organizer + staff flags), ToastContext
src/components/ ui (Button, Field, Status, Modal...), layout (sidebar, top bar, phone tabs, route guards)
src/pages/auth  Welcome, AccountType, Signup, Login, Forgot/Reset password, VerifyEmail, ProfileSetup
src/pages/app   Dashboard, Projects, ProjectForm/Detail, Events/Hackathons (Listing, Detail, ScheduleForm),
                Workspace, Calendar, Notifications, Profile, EditProfile, Settings, OrganizerHub, AdminOrganizers
src/lib/        format helpers, profileCodec (how professional fields are stored for now)
```

All API calls live in `src/api/services.js`. Pages never call axios directly.

## Flow

Welcome -> Account type -> Create account (or Log in) -> verify email from the email link -> Log in with username -> Profile setup (can be skipped) -> Dashboard.

Organizer rights come only from an approved club verification, never from account type. Staff pages appear only if the backend lets the user see `/api/admin/club-verifications/`.

## What was tested

Browser runs against a scratch copy of your backend (sqlite, nothing touched your Supabase): signup, blocked login before verification, profile setup, dashboard, project search and filters, create project (team and roles created), apply, owner accepts, event register / cancel / re-register, publish event with validation, hackathon create team / ask to join / accept / register team, notifications read and mark all, forgot and reset password, staff approvals, logout, protected routes, phone layout without sideways scroll.

Not tested: real email delivery, uploading a document from the organizer hub in a browser (the API call was tested), applicant joining a project team (blocked by backend gap 2).
