'use client';

import { Menu, Search } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { AccountMenu } from './AccountMenu';
import { Breadcrumb } from './Breadcrumb';
import { NotificationBell } from './NotificationBell';
import { useNavigation } from '@/components/shell/navigation';

export function Header({ pathname, onOpenMenu }: { pathname: string; onOpenMenu: () => void }) {
  const { navigate } = useNavigation();
  const search = useRef<HTMLInputElement>(null);

  useEffect(() => {
    function focusSearch(event: KeyboardEvent): void {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        search.current?.focus();
      }
    }
    window.addEventListener('keydown', focusSearch);
    return () => window.removeEventListener('keydown', focusSearch);
  }, []);

  return (
    <header className="app-head">
      <button type="button" className="btn sm ghost icon-only mobile-only" aria-label="Mở menu" onClick={onOpenMenu}><Menu size={20} /></button>
      <Breadcrumb pathname={pathname} />
      <form
        className="search-input-wrap"
        onSubmit={(event) => {
          event.preventDefault();
          const text = search.current?.value.trim();
          if (text) {
            navigate(`/search?q=${encodeURIComponent(text)}`);
          }
        }}
      >
        <span className="search-input-icon"><Search size={16} /></span>
        <input ref={search} placeholder="Tìm kiếm tri thức..." title="Ctrl K" aria-label="Tìm kiếm tri thức" />
      </form>
      <NotificationBell />
      <AccountMenu />
    </header>
  );
}
