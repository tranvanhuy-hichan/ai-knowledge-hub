'use client';

import { usePathname } from 'next/navigation';
import { useState } from 'react';
import { SetUp } from '@/features/orgs/SetUp';
import { useSession } from '@/lib/auth';
import { Header } from './Header';
import { NavigationProvider, useNavigation } from './navigation';
import { PageSkeleton } from './PageSkeleton';
import { Sidebar } from './Sidebar';

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <NavigationProvider>
      <Frame>{children}</Frame>
    </NavigationProvider>
  );
}

function Frame({ children }: { children: React.ReactNode }) {
  const { pendingPath } = useNavigation();
  const { org } = useSession();
  const pathname = usePathname();
  // menu and breadcrumb move with the click, not with the arrival of the page
  const shown = pendingPath ?? pathname;
  // false as soon as the new page is the current one: hidden while mounting, it could not measure itself
  const isWaiting = pendingPath !== null && pendingPath !== pathname;
  const [isOpen, setOpen] = useState(false);

  if (org === null) {
    return <SetUp />;
  }
  return (
    <div className="layout">
      {isOpen && <div className="scrim" onClick={() => setOpen(false)} />}
      <Sidebar pathname={shown} isOpen={isOpen} onNavigate={() => setOpen(false)} />
      <div className="main">
        <Header pathname={shown} onOpenMenu={() => setOpen(true)} />
        <main key={pathname} className="content page-fade-in">
          {isWaiting && <PageSkeleton path={pendingPath} />}
          {/* stays mounted: Next needs it to finish the change of page */}
          <div hidden={isWaiting}>{children}</div>
        </main>
      </div>
    </div>
  );
}
