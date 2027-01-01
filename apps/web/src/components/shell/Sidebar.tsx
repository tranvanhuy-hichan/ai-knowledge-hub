'use client';

import { Brand } from '@/components/Brand';
import Link from 'next/link';
import { useUnreadCount } from '@/features/reading/useUnreadCount';
import { findNavItem, NAV_GROUPS, type NavItem } from './nav';

export function Sidebar({ pathname, isOpen, onNavigate }: { pathname: string; isOpen: boolean; onNavigate: () => void }) {
  const activeHref = findNavItem(pathname).href;
  const unread = useUnreadCount();

  function link(item: NavItem) {
    const Icon = item.icon;
    return (
      <Link key={item.href} href={item.href} className={item.href === activeHref ? 'nav-item active' : 'nav-item'} onClick={onNavigate}>
        <Icon className="icon" size={18} />{item.label}
        {item.href === '/documents' && unread > 0 && <span className="nav-count" aria-label={`${unread} văn bản cần đọc`}>{unread > 99 ? '99+' : unread}</span>}
      </Link>
    );
  }

  return (
    <aside className={isOpen ? 'sidebar open' : 'sidebar'}>
      <Link className="brand-home" href="/" aria-label="Knowledge Hub – Trang chủ" onClick={onNavigate}><Brand /></Link>
      <nav aria-label="Điều hướng chính">
        {NAV_GROUPS.map((group) => (
          <div key={group.title}>
            <div className="nav-group">{group.title}</div>
            {group.items.map(link)}
          </div>
        ))}
      </nav>
    </aside>
  );
}
