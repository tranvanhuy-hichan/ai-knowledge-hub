'use client';

import { useQuery } from '@tanstack/react-query';
import { Loaded } from '@/components/ui';
import { request } from '@/lib/api';
import { PdfViewer } from './pdf/PdfViewer';

interface Original { text: string | null; pdf: Blob | null }

// The file needs the sign-in header, so it is fetched here and drawn from memory.
async function fetchOriginal(id: string): Promise<Original> {
  const response = await request(`/documents/${id}/preview`);
  if (response.headers.get('Content-Type')?.startsWith('text/plain')) {
    return { text: await response.text(), pdf: null };
  }
  return { text: null, pdf: await response.blob() };
}

export function DocumentPreview({ id }: { id: string }) {
  const query = useQuery({ queryKey: ['preview', id], queryFn: () => fetchOriginal(id), staleTime: Infinity });

  return (
    <div className="panel preview-panel">
      <Loaded query={query}>
        {(original) => {
          if (original.pdf !== null) {
            return <PdfViewer data={original.pdf} />;
          }
          return <pre className="preview">{original.text}</pre>;
        }}
      </Loaded>
    </div>
  );
}
