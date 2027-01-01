'use client';

import { useQuery } from '@tanstack/react-query';
import Link from 'next/link';
import { Children, useMemo } from 'react';
import { apiGet } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { WikiSummary } from '@/lib/types';

/** Turns every name that has a wiki page into a link to it. `skipId` is the page being read. */
export function useWikiLinks(skipId?: string): (text: string) => React.ReactNode {
  const org = useOrg();
  const query = useQuery({
    queryKey: ['wiki', 'names', org.id],
    queryFn: () => apiGet<WikiSummary[]>(`/orgs/${org.id}/wiki-names`),
    staleTime: 60_000,
  });

  const { pattern, ids } = useMemo(() => {
    const pages = (query.data ?? []).filter((page) => page.id !== skipId);
    const byName = new Map(pages.map((page) => [page.title.toLowerCase(), page.id]));
    // the longest first, so that a name is not cut by a shorter one inside it
    const names = [...byName.keys()].sort((a, b) => b.length - a.length)
      .map((name) => name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/ /g, '\\s+'));
    if (names.length === 0) {
      return { pattern: null, ids: byName };
    }
    return { pattern: new RegExp(`(?<![\\p{L}\\p{N}])(${names.join('|')})(?![\\p{L}\\p{N}])`, 'giu'), ids: byName };
  }, [query.data, skipId]);

  return (text: string) => {
    if (pattern === null) {
      return text;
    }
    // split keeps the captured names at the odd positions
    return text.normalize('NFC').split(pattern).map((part, index) => {
      const id = index % 2 === 1 ? ids.get(part.toLowerCase().replace(/\s+/g, ' ')) : undefined;
      if (id === undefined) {
        return part;
      }
      return <Link key={index} className="wiki-link" href={`/wiki/${id}`}>{part}</Link>;
    });
  };
}

/** The same for the children of an element, leaving the nested elements as they are. */
export function linkChildren(children: React.ReactNode, link: (text: string) => React.ReactNode): React.ReactNode {
  return Children.map(children, (child) => (typeof child === 'string' ? link(child) : child));
}
