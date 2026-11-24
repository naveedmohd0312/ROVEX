/** Turn any DRF / network error into one readable sentence. */
export function errorMessage(error, fallback = 'Something went wrong. Please try again.') {
  if (!error) return fallback;
  if (!error.response) {
    return error.code === 'ERR_NETWORK' || error.message === 'Network Error'
      ? 'Cannot reach the server. Check that the backend is running and try again.'
      : error.message || fallback;
  }
  const { status, data } = error.response;
  if (status === 429) return 'Too many attempts. Wait a moment and try again.';
  if (status >= 500) return 'The server had a problem. Please try again in a moment.';
  if (status === 403 && data?.detail) return String(data.detail);
  return flatten(data) || fallback;
}

function flatten(data) {
  if (!data) return '';
  if (typeof data === 'string') return data.startsWith('<') ? '' : data;
  if (Array.isArray(data)) return data.map(flatten).filter(Boolean).join(' ');
  if (typeof data === 'object') {
    if (data.error) return flatten(data.error);
    if (data.detail) return flatten(data.detail);
    return Object.entries(data)
      .map(([k, v]) => {
        const msg = flatten(v);
        if (!msg) return '';
        return k === 'non_field_errors' ? msg : `${labelOf(k)}: ${msg}`;
      })
      .filter(Boolean)
      .join(' ');
  }
  return '';
}

const labelOf = (k) => k.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());

/** Field-level errors for forms: { fieldName: 'message' } */
export function fieldErrors(error) {
  const data = error?.response?.data;
  if (!data || typeof data !== 'object' || Array.isArray(data)) return {};
  const out = {};
  Object.entries(data).forEach(([k, v]) => {
    const msg = flatten(v);
    if (msg && k !== 'error' && k !== 'detail') out[k] = msg;
  });
  return out;
}
