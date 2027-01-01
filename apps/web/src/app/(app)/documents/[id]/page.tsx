'use client';

import { useMutation, useQuery } from '@tanstack/react-query';
import { useParams } from 'next/navigation';
import { Loaded } from '@/components/ui';
import { DocumentHeader } from '@/features/documents/DocumentHeader';
import { DocumentPreview } from '@/features/documents/DocumentPreview';
import { SummaryPanel, type Summary } from '@/features/documents/SummaryPanel';
import { apiGet, apiSend } from '@/lib/api';
import type { DocumentItem } from '@/lib/types';

export default function DocumentPage() {
  const { id } = useParams<{ id: string }>();
  const query = useQuery({
    queryKey: ['document', id],
    queryFn: () => apiGet<DocumentItem>(`/documents/${id}`),
    refetchInterval: (state) => (['queued', 'processing'].includes(state.state.data?.status ?? '') ? 3000 : false),
  });
  const summarize = useMutation({ mutationFn: () => apiSend<Summary>('POST', `/documents/${id}/summary`) });

  return (
    <Loaded query={query}>
      {(document) => (
        <>
          <DocumentHeader document={document} onSummarize={() => summarize.mutate()} isSummarizing={summarize.isPending} />
          {summarize.error && <p className="error">{summarize.error.message}</p>}
          {summarize.data && <SummaryPanel result={summarize.data} onClose={summarize.reset} />}
          <DocumentPreview id={id} />
        </>
      )}
    </Loaded>
  );
}
