'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { apiSend } from '@/lib/api';

const DELAY_MS = 1000;

export type SaveState = 'saved' | 'pending' | 'failed';

/** Saves a while after the last change, one request at a time, and once more when leaving. */
export function useAutosave<T>(path: string, read: () => T | null) {
  const [state, setState] = useState<SaveState>('saved');
  const timer = useRef<number>();
  const waiting = useRef<T | null>(null);
  const queue = useRef<Promise<void>>(Promise.resolve());

  const flush = useCallback(() => {
    window.clearTimeout(timer.current);
    const body = waiting.current;
    if (body === null) {
      return queue.current;
    }
    waiting.current = null;
    queue.current = queue.current.then(async () => {
      try {
        await apiSend('PATCH', path, body);
        if (waiting.current === null) {
          setState('saved');
        }
      } catch {
        waiting.current ??= body;
        setState('failed');
      }
    });
    return queue.current;
  }, [path]);

  function changed(): void {
    const body = read();
    if (body === null) {
      return;
    }
    waiting.current = body;
    setState('pending');
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(flush, DELAY_MS);
  }

  useEffect(() => {
    function warn(event: BeforeUnloadEvent): void {
      if (waiting.current !== null) {
        event.preventDefault();
      }
    }
    window.addEventListener('beforeunload', warn);
    return () => {
      window.removeEventListener('beforeunload', warn);
      flush();
    };
  }, [flush]);

  return { state, changed, flush };
}
