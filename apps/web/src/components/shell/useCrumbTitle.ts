'use client';

import { useQuery } from '@tanstack/react-query';
import { apiGet } from '@/lib/api';
import type { DocumentItem } from '@/lib/types';

/** What the last step of the breadcrumb says: a document goes by its name. */
export function useCrumbTitle(pathname: string): string {
  const documentId = /^\/documents\/([^/]+)$/.exec(pathname)?.[1];
  // the same key as the document page, so the name is fetched once
  const query = useQuery({
    queryKey: ['document', documentId],
    queryFn: () => apiGet<DocumentItem>(`/documents/${documentId}`),
    enabled: documentId !== undefined,
  });
  if (documentId === undefined) {
    return 'Chi tiết';
  }
  return query.data?.name ?? '…';
}
