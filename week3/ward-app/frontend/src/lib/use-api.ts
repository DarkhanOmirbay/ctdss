"use client";

import { usePathname, useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

import { ApiError } from "./api";

interface State<T> {
  key: string | null;
  data?: T;
  error?: string;
}

/**
 * Loads data for a key and aborts stale requests. `loading` is derived from the key, so no
 * state is set synchronously inside the effect; previous data stays visible while reloading.
 */
export function useApi<T>(key: string | null, loader: (signal: AbortSignal) => Promise<T>) {
  const [nonce, setNonce] = useState(0);
  const [state, setState] = useState<State<T>>({ key: null });
  const loaderRef = useRef(loader);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    loaderRef.current = loader;
  });

  const requestKey = key === null ? null : `${key}#${nonce}`;

  useEffect(() => {
    if (requestKey === null) return;
    const controller = new AbortController();
    loaderRef.current(controller.signal).then(
      (data) => setState({ key: requestKey, data }),
      (err: Error) => {
        if (err.name === "AbortError") return;
        if (err instanceof ApiError && err.status === 401) {
          router.replace(`/login?next=${encodeURIComponent(pathname)}`); // session expired
          return;
        }
        setState((s) => ({ key: requestKey, data: s.data, error: err.message }));
      },
    );
    return () => controller.abort();
  }, [requestKey, router, pathname]);

  const reload = useCallback(() => setNonce((n) => n + 1), []);
  return {
    data: state.data,
    error: state.key === requestKey ? state.error : undefined,
    loading: requestKey !== null && state.key !== requestKey,
    reload,
  };
}
