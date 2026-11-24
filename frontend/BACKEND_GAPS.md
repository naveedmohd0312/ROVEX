# Backend gaps found while building the frontend

The frontend does not fake any of these. Where the backend cannot do something, the screen leaves it out or says so.

## Needed for the frontend to work fully

1. **CORS (production only).** Add `django-cors-headers` and allow the frontend origin. Development works without it because Vite proxies `/api`.
2. **Project team id.** `ProjectSerializer` does not return the team id. An accepted applicant must call `POST /api/teams/<team_id>/join/`, but cannot find the id (`/teams/my/` only lists teams you already belong to). Add `team_id` to `ProjectSerializer`. The frontend already reads `project.team_id` and shows the Join button once it exists.
3. **Verification links.** The verification email links to the backend (`/api/auth/verify-email/?uid=&token=`), so the user sees JSON. Build the link to `<FRONTEND_URL>/verify-email?uid=&token=` instead. The page already exists. Same for password reset: link to `<FRONTEND_URL>/reset-password?uid=&token=` (the page also accepts manual entry).
4. **Resend verification email.** No endpoint. A user who loses the first email is locked out.
5. **Staff flag.** `/api/profile/me/` should return `is_staff`. The app currently probes a staff-only URL and treats 403 as "not staff" (this prints a harmless 403 in the browser console).
6. **Organizer documents.** `ClubOrganizerVerificationSerializer` does not list documents, so a staff reviewer cannot open them from the app. Add a staff-only document list or download endpoint.

## Features in the frontend prompt that the backend does not have

| Prompt item | What the frontend does now |
|---|---|
| Full name | Shows username. `first_name` / `last_name` are ignored by register and profile PATCH |
| Current academic year (1st-4th) | Not shown. Only graduation year exists |
| Profile picture | Initials avatar |
| Portfolio, LinkedIn, GitHub links | Not shown |
| Professional work-experience list (company, role, type, dates, tech) | One free-text "Past companies and experience" field stored at the end of `professional_bio` (see `src/lib/profileCodec.js`) |
| Employment status (working / not working) | Stored as company = "Not currently employed" |
| Change password inside the app | Settings sends a reset email instead (`POST /auth/password-reset/`) |
| Delete account | Not shown |
| Privacy settings | Placeholder text only |
| Event categories | Not shown |
| Project deadlines on the calendar | Calendar shows events and hackathons only |
| Public profile page for other users | Not available. Usernames are plain text |
| Mark all notifications read | Done by marking each one |
| Cancel a team's hackathon registration | No endpoint (only individual registrations can be cancelled) |

When you add the real fields, only `src/lib/profileCodec.js`, `ProfileForm.jsx`, `Profile.jsx` and `Settings.jsx` need to change.

## Endpoint map (screen -> API)

| Screen | Endpoints |
|---|---|
| Sign up / log in / log out | `POST auth/register/`, `GET auth/check-username/`, `POST auth/login/`, `POST auth/logout/` |
| Verify / reset | `GET auth/verify-email/`, `POST auth/password-reset/`, `POST auth/password-reset/confirm/` |
| Profile and skills | `GET/PATCH profile/me/`, `GET skills/`, `GET/POST my-skills/`, `PATCH/DELETE my-skills/<id>/` |
| Projects | `GET projects/`, `GET projects/<id>/`, `POST projects/create/`, `PATCH/DELETE projects/<id>/manage/` |
| Roles | `GET/POST projects/<id>/roles/`, `DELETE project-roles/<id>/`, `POST project-roles/<id>/skills/`, `DELETE project-role-skills/<id>/` |
| Applications | `POST projects/apply/`, `GET applications/my/`, `GET projects/<id>/applications/`, `PATCH applications/<id>/status/` |
| Project teams | `POST projects/<id>/team/create/`, `GET teams/my/`, `POST teams/<id>/join/`, `POST teams/<id>/leave/` |
| Events | `GET events/`, `GET events/<id>/`, `POST events/create/`, `PATCH/DELETE events/<id>/manage/`, `POST events/<id>/register/`, `GET events/my-registrations/`, `POST event-registrations/<id>/cancel/`, `GET events/<id>/registrations/` |
| Hackathons | `GET hackathons/`, `GET hackathons/<id>/`, `POST hackathons/create/`, `PATCH/DELETE hackathons/<id>/manage/` |
| Hackathon teams | `GET/POST hackathons/<id>/teams/`, `POST hackathon-teams/<id>/join-requests/`, `GET hackathon-teams/<id>/join-requests/list/`, `GET hackathon-teams/my-join-requests/`, `PATCH hackathon-join-requests/<id>/review/`, `POST hackathon-join-requests/<id>/withdraw/`, `DELETE hackathon-teams/<id>/leave/`, `DELETE hackathon-teams/<id>/members/<user>/remove/` |
| Hackathon registration | `POST hackathons/<id>/register/individual/`, `POST hackathon-teams/<id>/register/`, `GET hackathons/my-registrations/`, `POST hackathon-registrations/<id>/cancel/`, `GET hackathons/<id>/registrations/` |
| Organizer | `GET my-club-verifications/`, `POST club-verifications/`, `POST organizer-documents/` (multipart), `GET admin/club-verifications/`, `PATCH admin/club-verifications/<id>/review/` |
| Notifications | `GET notifications/`, `GET notifications/unread-count/`, `PATCH/DELETE notifications/<id>/` |

## Pagination

Lists are plain arrays today. If you switch on DRF pagination, the frontend's `list()` helper in `src/api/services.js` already follows `next` and reads `results`, so nothing breaks.
