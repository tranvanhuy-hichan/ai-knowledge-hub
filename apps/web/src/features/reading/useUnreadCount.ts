'use client';

import { useQuery } from '@tanstack/react-query';
import { apiGet } from '@/lib/api';
import { useOrg } from '@/lib/auth';

/** How many documents this person was asked to read and has not confirmed. */
export function useUnreadCount(): number {
  const org = useOrg();
  const query = useQuery({
    queryKey: ['readings', 'unread'],
    queryFn: () => apiGet<{ count: number }>(`/orgs/${org.id}/readings/unread`),
    refetchInterval: 30_000,
  });
  return query.data?.count ?? 0;
}
