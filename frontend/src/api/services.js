/**
 * API service layer. Every function maps to a real route in the Django backend (api/urls.py).
 * UI components never call axios directly.
 *
 * List endpoints currently return plain arrays. If you later switch on DRF pagination they return
 * { count, next, previous, results } instead. `list()` below handles both shapes and follows `next`.
 */
import client from './client';

const body = (p) => p.then((r) => r.data);

const clean = (params = {}) =>
  Object.fromEntries(Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined));

async function list(path, params) {
  const first = await client.get(path, { params: clean(params) });
  if (Array.isArray(first.data)) return first.data;
  const out = [...(first.data?.results || [])];
  let next = first.data?.next;
  let guard = 0;
  while (next && guard < 20) {
    const res = await client.get(next); // absolute URL from DRF
    out.push(...(res.data?.results || []));
    next = res.data?.next;
    guard += 1;
  }
  return out;
}

export const authApi = {
  register: (data) => body(client.post('/auth/register/', data)),
  login: (data) => body(client.post('/auth/login/', data)),
  logout: () => body(client.post('/auth/logout/')),
  checkUsername: (username) => body(client.get('/auth/check-username/', { params: { username } })),
  verifyEmail: (uid, token) => body(client.get('/auth/verify-email/', { params: { uid, token } })),
  requestPasswordReset: (email) => body(client.post('/auth/password-reset/', { email })),
  confirmPasswordReset: (data) => body(client.post('/auth/password-reset/confirm/', data)),
};

export const profileApi = {
  me: () => body(client.get('/profile/me/')),
  update: (data) => body(client.patch('/profile/me/', data)),
};

export const skillsApi = {
  catalog: () => list('/skills/'),
  mine: () => list('/my-skills/'),
  add: (data) => body(client.post('/my-skills/', data)),
  update: (id, data) => body(client.patch(`/my-skills/${id}/`, data)),
  remove: (id) => client.delete(`/my-skills/${id}/`),
};

export const projectsApi = {
  list: (params) => list('/projects/', params),
  get: (id) => body(client.get(`/projects/${id}/`)),
  create: (data) => body(client.post('/projects/create/', data)),
  update: (id, data) => body(client.patch(`/projects/${id}/manage/`, data)),
  remove: (id) => client.delete(`/projects/${id}/manage/`),
  apply: (data) => body(client.post('/projects/apply/', data)),
  applications: (id) => list(`/projects/${id}/applications/`),
  myApplications: () => list('/applications/my/'),
  setApplicationStatus: (id, status) => body(client.patch(`/applications/${id}/status/`, { status })),
  // roles that belong to a project
  roles: (id) => list(`/projects/${id}/roles/`),
  addRole: (id, data) => body(client.post(`/projects/${id}/roles/`, data)),
  updateRole: (roleId, data) => body(client.patch(`/project-roles/${roleId}/`, data)),
  removeRole: (roleId) => client.delete(`/project-roles/${roleId}/`),
  addRoleSkill: (roleId, data) => body(client.post(`/project-roles/${roleId}/skills/`, data)),
  removeRoleSkill: (id) => client.delete(`/project-role-skills/${id}/`),
};

export const teamsApi = {
  create: (projectId) => body(client.post(`/projects/${projectId}/team/create/`)),
  mine: () => list('/teams/my/'),
  get: (id) => body(client.get(`/teams/${id}/`)),
  join: (teamId) => body(client.post(`/teams/${teamId}/join/`)),
  leave: (teamId) => body(client.post(`/teams/${teamId}/leave/`)),
};

export const eventsApi = {
  list: (params) => list('/events/', params),
  get: (id) => body(client.get(`/events/${id}/`)),
  create: (data) => body(client.post('/events/create/', data)),
  update: (id, data) => body(client.patch(`/events/${id}/manage/`, data)),
  remove: (id) => client.delete(`/events/${id}/manage/`),
  register: (id) => body(client.post(`/events/${id}/register/`)),
  myRegistrations: () => list('/events/my-registrations/'),
  registrations: (id) => list(`/events/${id}/registrations/`),
  cancelRegistration: (registrationId) => body(client.post(`/event-registrations/${registrationId}/cancel/`)),
};

export const hackathonsApi = {
  list: (params) => list('/hackathons/', params),
  get: (id) => body(client.get(`/hackathons/${id}/`)),
  create: (data) => body(client.post('/hackathons/create/', data)),
  update: (id, data) => body(client.patch(`/hackathons/${id}/manage/`, data)),
  remove: (id) => client.delete(`/hackathons/${id}/manage/`),
  teams: (id) => list(`/hackathons/${id}/teams/`),
  createTeam: (id, data) => body(client.post(`/hackathons/${id}/teams/`, data)),
  team: (teamId) => body(client.get(`/hackathon-teams/${teamId}/`)),
  requestToJoin: (teamId, data) => body(client.post(`/hackathon-teams/${teamId}/join-requests/`, data)),
  myJoinRequests: () => list('/hackathon-teams/my-join-requests/'),
  teamJoinRequests: (teamId) => list(`/hackathon-teams/${teamId}/join-requests/list/`),
  reviewJoinRequest: (requestId, status) => body(client.patch(`/hackathon-join-requests/${requestId}/review/`, { status })),
  withdrawJoinRequest: (requestId) => body(client.delete(`/hackathon-join-requests/${requestId}/withdraw/`)),
  registerIndividual: (id) => body(client.post(`/hackathons/${id}/register/individual/`)),
  registerTeam: (teamId) => body(client.post(`/hackathon-teams/${teamId}/register/`)),
  myRegistrations: () => list('/hackathons/my-registrations/'),
  cancelRegistration: (registrationId) => body(client.post(`/hackathon-registrations/${registrationId}/cancel/`)),
  registrations: (id) => list(`/hackathons/${id}/registrations/`),
  leaveTeam: (teamId) => body(client.delete(`/hackathon-teams/${teamId}/leave/`)),
  removeMember: (teamId, userId) => client.delete(`/hackathon-teams/${teamId}/members/${userId}/remove/`),
};

export const organizerApi = {
  myVerifications: () => list('/my-club-verifications/'),
  apply: (data) => body(client.post('/club-verifications/', data)),
  uploadDocument: (verificationId, file) => {
    const form = new FormData();
    form.append('verification', verificationId);
    form.append('document', file);
    return body(client.post('/organizer-documents/', form));
  },
  // staff only
  adminList: (params) => list('/admin/club-verifications/', params),
  adminReview: (id, data) => body(client.patch(`/admin/club-verifications/${id}/review/`, data)),
};

export const notificationsApi = {
  list: () => list('/notifications/'),
  unreadCount: () => body(client.get('/notifications/unread-count/')),
  markRead: (id) => body(client.patch(`/notifications/${id}/`)),
  remove: (id) => body(client.delete(`/notifications/${id}/`)),
};
