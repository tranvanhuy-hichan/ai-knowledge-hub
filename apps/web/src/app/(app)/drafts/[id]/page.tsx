'use client';

import { useQuery } from '@tanstack/react-query';
import { useParams } from 'next/navigation';
import { Loaded } from '@/components/ui';
import { DocEditor, type Draft } from '@/features/drafts/DocEditor';
import { apiGet } from '@/lib/api';

export default function DraftPage() {
  const { id } = useParams<{ id: string }>();
  // the editor owns the text once loaded, so it is read again only when the page is opened again
  const query = useQuery({
    queryKey: ['draft', id],
    queryFn: () => apiGet<Draft>(`/drafts/${id}`),
    staleTime: Infinity,
    gcTime: 0,
    refetchOnWindowFocus: false,
  });
  return <Loaded query={query}>{(draft) => <DocEditor key={draft.id} draft={draft} />}</Loaded>;
}
