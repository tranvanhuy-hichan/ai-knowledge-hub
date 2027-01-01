'use client';

import { useQuery } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { Empty, Loaded } from '@/components/ui';
import { request } from '@/lib/api';

interface Original { text: string | null; pdf: Blob | null }

// The file needs the sign-in header, so it is fetched here and shown from memory.
async function fetchOriginal(id: string): Promise<Original> {
  const response = await request(`/documents/${id}/preview`);
  if (response.headers.get('Content-Type')?.startsWith('text/plain')) {
    return { text: await response.text(), pdf: null };
  }
  return { text: null, pdf: new Blob([await response.arrayBuffer()], { type: 'application/pdf' }) };
}

function PdfFrame({ pdf, name }: { pdf: Blob; name: string }) {
  const [url, setUrl] = useState('');

  useEffect(() => {
    const created = URL.createObjectURL(pdf);
    setUrl(created);
    return () => URL.revokeObjectURL(created);
  }, [pdf]);

  // many phone browsers have no built-in PDF viewer and would show an empty box
  if (navigator.pdfViewerEnabled === false) {
    return <Empty text="Trình duyệt này không xem được PDF. Hãy bấm Tải xuống." />;
  }
  if (url === '') {
    return null;
  }
  return <iframe className="preview" src={url} title={name} />;
}

export function DocumentPreview({ id, name }: { id: string; name: string }) {
  const query = useQuery({ queryKey: ['preview', id], queryFn: () => fetchOriginal(id), staleTime: Infinity });

  return (
    <div className="panel">
      <Loaded query={query}>
        {(original) => {
          if (original.pdf !== null) {
            return <PdfFrame pdf={original.pdf} name={name} />;
          }
          return <pre className="preview">{original.text}</pre>;
        }}
      </Loaded>
    </div>
  );
}
