'use client';

import { Suspense } from 'react';
import { AppShell } from '@/components/shell/AppShell';
import { ListSkeleton } from '@/components/ui';
import { SessionProvider } from '@/lib/auth';

export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <SessionProvider fallback={<ListSkeleton />}>
      <AppShell>
        <Suspense fallback={<ListSkeleton />}>{children}</Suspense>
      </AppShell>
    </SessionProvider>
  );
}
