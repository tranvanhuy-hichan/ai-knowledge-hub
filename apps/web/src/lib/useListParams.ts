'use client';

import { usePathname, useRouter, useSearchParams } from 'next/navigation';

// Page number and filters live in the URL, so going back restores them.
export function useListParams() {
  const router = useRouter();
  const pathname = usePathname();
  const params = useSearchParams();

  function get(name: string): string {
    return params.get(name) ?? '';
  }

  function write(next: URLSearchParams): void {
    router.replace(`${pathname}?${next.toString()}`, { scroll: false });
  }

  function setFilter(name: string, value: string): void {
    const next = new URLSearchParams(params.toString());
    next.set(name, value);
    next.delete('page');
    write(next);
  }

  function setPage(page: number): void {
    const next = new URLSearchParams(params.toString());
    next.set('page', String(page));
    write(next);
  }

  return { get, setFilter, page: Number(params.get('page')) || 1, setPage };
}
