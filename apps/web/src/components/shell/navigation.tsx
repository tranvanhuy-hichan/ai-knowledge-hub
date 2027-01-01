'use client';

import { usePathname, useRouter } from 'next/navigation';
import { createContext, useCallback, useContext, useEffect, useState } from 'react';

// Next keeps the old page up until the new one is ready (seconds, the first time in development).
// This remembers where the person is going, so the shell can show that page's skeleton at once.
const GIVE_UP_MS = 15_000;

interface Navigation { pendingPath: string | null; navigate: (href: string) => void }

const NavigationContext = createContext<Navigation>({ pendingPath: null, navigate: () => {} });

export const useNavigation = () => useContext(NavigationContext);

/** The anchor of a plain left click that stays inside the application, otherwise null. */
function internalLink(event: MouseEvent): URL | null {
  const anchor = (event.target as Element).closest?.('a[href]');
  if (!(anchor instanceof HTMLAnchorElement) || anchor.target === '_blank' || anchor.hasAttribute('download')) {
    return null;
  }
  if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
    return null;
  }
  const url = new URL(anchor.href);
  return url.origin === window.location.origin ? url : null;
}

export function NavigationProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [pendingPath, setPendingPath] = useState<string | null>(null);

  // only the query changing keeps the same page, which has its own loading states
  const expect = useCallback((target: string) => {
    setPendingPath(target === window.location.pathname ? null : target);
  }, []);

  useEffect(() => setPendingPath(null), [pathname]);

  useEffect(() => {
    if (pendingPath === null) {
      return;
    }
    const timer = window.setTimeout(() => setPendingPath(null), GIVE_UP_MS);
    return () => window.clearTimeout(timer);
  }, [pendingPath]);

  useEffect(() => {
    // capture: Next's own link handler stops the event's default before it bubbles up
    function onClick(event: MouseEvent): void {
      const url = internalLink(event);
      if (url) {
        expect(url.pathname);
      }
    }
    document.addEventListener('click', onClick, true);
    return () => document.removeEventListener('click', onClick, true);
  }, [expect]);

  const navigate = useCallback((href: string) => {
    expect(new URL(href, window.location.origin).pathname);
    router.push(href);
  }, [expect, router]);

  return <NavigationContext.Provider value={{ pendingPath, navigate }}>{children}</NavigationContext.Provider>;
}
