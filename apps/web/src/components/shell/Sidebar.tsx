'use client';

import { Layers } from 'lucide-react';
import Link from 'next/link';
import { findNavItem, NAV_GROUPS, type NavItem } from './nav';

export function Sidebar({ pathname, isOpen, onNavigate }: { pathname: string; isOpen: boolean; onNavigate: () => void }) {
  const activeHref = findNavItem(pathname).href;

  function link(item: NavItem) {
    const Icon = item.icon;
    return (
      <Link key={item.href} href={item.href} className={item.href === activeHref ? 'nav-item active' : 'nav-item'} onClick={onNavigate}>
        <Icon className="icon" size={18} />{item.label}
      </Link>
    );
  }

  return (
    <aside className={isOpen ? 'sidebar open' : 'sidebar'}>
      <div className="brand"><span className="brand-mark"><Layers size={20} /></span>KnowledgeHub</div>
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
