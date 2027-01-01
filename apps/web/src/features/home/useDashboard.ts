'use client';

import { useQuery } from '@tanstack/react-query';
import { apiGet } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { Dashboard } from '@/lib/types';

export function useDashboard() {
  const org = useOrg();
  return useQuery({ queryKey: ['dashboard', org.id], queryFn: () => apiGet<Dashboard>(`/orgs/${org.id}/dashboard`) });
}
