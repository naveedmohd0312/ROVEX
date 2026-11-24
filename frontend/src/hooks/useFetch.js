import { useCallback, useEffect, useRef, useState } from 'react';
import { errorMessage } from '../api/errors';

/** Runs an async loader and exposes { data, loading, error, reload }. Re-runs when deps change. */
export function useFetch(loader, deps = [], { initial = null, enabled = true } = {}) {
  const [data, setData] = useState(initial);
  const [loading, setLoading] = useState(enabled);
  const [error, setError] = useState('');
  const seq = useRef(0);
  const loaderRef = useRef(loader);
  loaderRef.current = loader;

  const run = useCallback(async () => {
    const my = ++seq.current;
    setLoading(true);
    setError('');
    try {
      const res = await loaderRef.current();
      if (my === seq.current) setData(res);
    } catch (e) {
      if (my === seq.current) setError(errorMessage(e, 'Could not load this. Please try again.'));
    } finally {
      if (my === seq.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!enabled) { setLoading(false); return undefined; }
    run();
    return () => { seq.current += 1; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [enabled, ...deps]);

  return { data, loading, error, reload: run, setData };
}

/** Wraps an action so it cannot be fired twice at once. */
export function useAction() {
  const [busy, setBusy] = useState(false);
  const run = useCallback(async (fn) => {
    if (busy) return undefined;
    setBusy(true);
    try { return await fn(); } finally { setBusy(false); }
  }, [busy]);
  return [busy, run];
}

export function useDebounced(value, ms = 300) {
  const [v, setV] = useState(value);
  useEffect(() => { const t = setTimeout(() => setV(value), ms); return () => clearTimeout(t); }, [value, ms]);
  return v;
}
