'use client';

import { ArrowLeft, ChevronRight } from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { findNavItem } from './nav';
import { useBackHistory } from './useBackHistory';
import { useCrumbTitle } from './useCrumbTitle';
import { useNavigation } from '@/components/shell/navigation';

export function Breadcrumb({ pathname }: { pathname: string }) {
  const router = useRouter();
  const { navigate } = useNavigation();
  const canGoBack = useBackHistory(pathname);
  const section = findNavItem(pathname);
  const title = useCrumbTitle(pathname);
  const isSubPage = pathname !== section.href;
  // A page opened directly has nothing to go back to, so it goes to its parent.
  const parent = isSubPage ? section.href : '/';

  function goBack(): void {
    if (canGoBack) {
      router.back();
      return;
    }
    navigate(parent);
  }

  return (
    <nav className="crumb" aria-label="Đường dẫn">
      <button type="button" className="back" aria-label="Quay lại" title="Quay lại" disabled={!canGoBack && pathname === '/'} onClick={goBack}><ArrowLeft size={18} /></button>
      <span className="trail">
        <Link href="/">Trang chủ</Link>
        <ChevronRight className="icon" size={14} />
        {isSubPage ? (
          <>
            <Link href={section.href}>{section.label}</Link>
            <ChevronRight className="icon" size={14} />
            <b title={title}>{title}</b>
          </>
        ) : (
          <b>{section.label}</b>
        )}
      </span>
    </nav>
  );
}
