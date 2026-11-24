import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { authApi, organizerApi, profileApi } from '../api/services';
import client, { setUnauthorizedHandler, tokenStore } from '../api/client';

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

const PENDING_TYPE_KEY = 'rovex.accountType';
const readType = () => { try { return sessionStorage.getItem(PENDING_TYPE_KEY); } catch { return null; } };

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => tokenStore.get());
  const [me, setMe] = useState(null); // { id, username, email, account_type, profile }
  const [approvedClubs, setApprovedClubs] = useState([]);
  const [isStaff, setIsStaff] = useState(false);
  const [loading, setLoading] = useState(!!tokenStore.get());
  const [accountType, setAccountTypeState] = useState(readType);

  const setAccountType = useCallback((type) => {
    setAccountTypeState(type);
    try { sessionStorage.setItem(PENDING_TYPE_KEY, type); } catch { /* storage blocked */ }
  }, []);

  const reset = useCallback(() => {
    tokenStore.clear();
    setToken(null);
    setMe(null);
    setApprovedClubs([]);
    setIsStaff(false);
  }, []);

  const loadSession = useCallback(async () => {
    const profile = await profileApi.me();
    // Organizer rights are separate from account type: only an approved club verification grants them.
    // The backend has no "am I staff" field; the staff-only list answers 200 for staff and 403 for everyone else.
    // Both are awaited so guarded pages (publish forms, staff pages) never decide before they are known.
    const [clubs, staff] = await Promise.all([
      organizerApi.myVerifications().then((v) => v.filter((x) => x.status === 'approved')).catch(() => []),
      client.get('/admin/club-verifications/', { params: { status: 'pending' } }).then(() => true).catch(() => false),
    ]);
    setApprovedClubs(clubs);
    setIsStaff(staff);
    setMe(profile);
    return profile;
  }, []);

  useEffect(() => { setUnauthorizedHandler(reset); }, [reset]);

  useEffect(() => {
    if (!token) { setLoading(false); return; }
    let alive = true;
    setLoading(true);
    loadSession()
      .catch((e) => { if (alive && e.response?.status === 401) reset(); })
      .finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, [token, loadSession, reset]);

  const login = useCallback(async (username, password) => {
    const res = await authApi.login({ username, password });
    tokenStore.set(res.token);
    setToken(res.token);
    return res;
  }, []);

  const logout = useCallback(async () => {
    try { await authApi.logout(); } catch { /* token may already be gone */ }
    reset();
  }, [reset]);

  const refreshProfile = useCallback(() => loadSession(), [loadSession]);

  const value = useMemo(() => ({
    token, me, loading, isAuthenticated: !!token && !!me,
    accountType: me?.account_type || accountType,
    setAccountType, login, logout, refreshProfile,
    approvedClubs, isOrganizer: approvedClubs.length > 0, isStaff,
    reloadClubs: () => organizerApi.myVerifications().then((v) => setApprovedClubs(v.filter((x) => x.status === 'approved'))),
  }), [token, me, loading, accountType, setAccountType, login, logout, refreshProfile, approvedClubs, isStaff]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
