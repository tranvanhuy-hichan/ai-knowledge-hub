'use client';

import { useQuery } from '@tanstack/react-query';
import { apiGet } from '@/lib/api';
import type { ReadState } from '@/lib/types';

export function useReadState(documentId: string) {
  return useQuery({ queryKey: ['reading', documentId], queryFn: () => apiGet<ReadState>(`/documents/${documentId}/reading`) });
}
