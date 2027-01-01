'use client';

import { useMutation, useQuery } from '@tanstack/react-query';
import { ArrowLeftRight, GitCompare } from 'lucide-react';
import { useState } from 'react';
import { ListSkeleton, Loaded } from '@/components/ui';
import { CompareResult, type Comparison } from '@/features/compare/CompareResult';
import { DocumentSlot } from '@/features/compare/DocumentSlot';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { DocumentItem, Page } from '@/lib/types';

export default function ComparePage() {
  const org = useOrg();
  const [first, setFirst] = useState('');
  const [second, setSecond] = useState('');
  const query = useQuery({
    queryKey: ['documents', 'compare', org.id],
    queryFn: () => apiGet<Page<DocumentItem>>(`/orgs/${org.id}/documents?status=ready&sort=name&pageSize=100`),
  });
  const compare = useMutation({
    mutationFn: () => apiSend<Comparison>('POST', '/documents/compare', { firstId: first, secondId: second }),
  });
  const documents = query.data?.items ?? [];
  const nameOf = (id: string) => documents.find((item) => item.id === id)?.name ?? '';
  const isReady = first !== '' && second !== '';

  // a result belongs to the pair it was made from
  function change(update: () => void): void {
    update();
    compare.reset();
  }

  return (
    <>
      <div className="toolbar"><h1>So sánh tài liệu</h1></div>
      <Loaded query={query}>
        {() => (
          <>
            <section className="panel compare-pick">
              <div className="compare-slots">
                <DocumentSlot label="Tài liệu thứ nhất" documents={documents} value={first} taken={second} onChoose={(id) => change(() => setFirst(id))} />
                <button
                  type="button" className="btn icon-only compare-swap" aria-label="Đổi chỗ hai tài liệu" title="Đổi chỗ" disabled={first === '' && second === ''}
                  onClick={() => change(() => { setFirst(second); setSecond(first); })}
                >
                  <ArrowLeftRight size={16} />
                </button>
                <DocumentSlot label="Tài liệu thứ hai" documents={documents} value={second} taken={first} onChoose={(id) => change(() => setSecond(id))} />
              </div>
              <button type="button" className="btn primary compare-run" disabled={!isReady || compare.isPending} onClick={() => compare.mutate()}>
                <GitCompare size={16} />{compare.isPending ? 'Đang so sánh, vui lòng đợi' : 'So sánh'}
              </button>
              {compare.isError && <p className="error">{compare.error.message}</p>}
            </section>
            {compare.isPending && <div className="panel"><ListSkeleton rows={6} /></div>}
            {compare.data && <CompareResult result={compare.data} firstName={nameOf(first)} secondName={nameOf(second)} />}
          </>
        )}
      </Loaded>
    </>
  );
}
