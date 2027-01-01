'use client';

import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { createContext, useContext, useEffect, useState } from 'react';
import { apiGet, getToken, setToken } from './api';
import type { Org, User } from './types';

interface Session {
  user: User;
  org: Org | null;
  signOut: () => void;
}

const SessionContext = createContext<Session | null>(null);

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (session === null) {
    throw new Error('useSession must be used inside SessionProvider');
  }
  return session;
}

export function useOrg(): Org {
  const { org } = useSession();
  if (org === null) {
    throw new Error('No organization selected');
  }
  return org;
}

export function SessionProvider({ children, fallback }: { children: React.ReactNode; fallback: React.ReactNode }) {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [isSignedIn, setSignedIn] = useState(false);

  useEffect(() => {
    if (getToken() === null) {
      router.replace('/login');
      return;
    }
    setSignedIn(true);
  }, [router]);

  const me = useQuery({
    queryKey: ['me'],
    queryFn: () => apiGet<{ user: User; organizations: Org[] }>('/me'),
    enabled: isSignedIn,
  });
  if (me.isError) {
    return <p className="state error">{me.error.message}</p>;
  }
  if (me.data === undefined) {
    return <>{fallback}</>;
  }

  const session: Session = {
    user: me.data.user,
    org: me.data.organizations[0] ?? null,
    signOut: () => {
      setToken(null);
      queryClient.clear();
      router.replace('/login');
    },
  };
  return <SessionContext.Provider value={session}>{children}</SessionContext.Provider>;
}
