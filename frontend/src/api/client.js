import axios from 'axios';

const TOKEN_KEY = 'rovex.token';

export const tokenStore = {
  get() { try { return localStorage.getItem(TOKEN_KEY); } catch { return null; } },
  set(v) { try { localStorage.setItem(TOKEN_KEY, v); } catch { /* storage blocked */ } },
  clear() { try { localStorage.removeItem(TOKEN_KEY); } catch { /* storage blocked */ } },
};

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: { Accept: 'application/json' },
});

// DRF TokenAuthentication expects:  Authorization: Token <key>
client.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
});

let onUnauthorized = null;
export const setUnauthorizedHandler = (fn) => { onUnauthorized = fn; };

client.interceptors.response.use(
  (res) => res,
  (error) => {
    const sentToken = !!error.config?.headers?.Authorization;
    const url = error.config?.url || '';
    const isAuthCall = url.includes('/auth/login/') || url.includes('/auth/register/');
    // A rejected token means the session is over (logged out elsewhere, password reset, ...).
    if (error.response?.status === 401 && sentToken && !isAuthCall && onUnauthorized) onUnauthorized();
    return Promise.reject(error);
  },
);

export default client;
