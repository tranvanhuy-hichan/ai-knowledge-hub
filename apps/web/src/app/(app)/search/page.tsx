'use client';

import { useQuery } from '@tanstack/react-query';
import Link from 'next/link';
import { Empty, Loaded, PageTitle } from '@/components/ui';
import { apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { SearchHit } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

export default function SearchPage() {
  const org = useOrg();
  const text = useListParams().get('q');
  const query = useQuery({
    queryKey: ['search', org.id, text],
    queryFn: () => apiSend<SearchHit[]>('POST', `/orgs/${org.id}/search`, { query: text, limit: 20 }),
    enabled: text !== '',
  });

  return (
    <>
      <PageTitle title={text ? `Kết quả cho “${text}”` : 'Tìm kiếm'} />
      {text !== '' && (
        <Loaded query={query}>
          {(hits) => (
            <>
              {hits.length === 0 && <Empty text="Không có kết quả phù hợp." />}
              {hits.map((hit) => (
                <Link key={hit.chunkId} className="result" href={`/documents/${hit.documentId}`}>
                  <b>{hit.documentName}</b> <span className="tag accent">Trang {hit.pageNumber}</span>
                  <p>{hit.content.slice(0, 400)}</p>
                </Link>
              ))}
            </>
          )}
        </Loaded>
      )}
    </>
  );
}
