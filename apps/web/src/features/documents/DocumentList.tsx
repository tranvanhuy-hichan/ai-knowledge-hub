'use client';

import { useQuery } from '@tanstack/react-query';
import { Search } from 'lucide-react';
import { Loaded, Pagination } from '@/components/ui';
import { apiGet, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { DocumentItem, Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';
import { DocumentTable } from './DocumentTable';

const TYPES = [
  { value: '', label: 'Tất cả' }, { value: 'pdf', label: 'PDF' },
  { value: 'docx', label: 'DOC' }, { value: 'xlsx', label: 'XLS' },
];

function isWorking(documents: DocumentItem[]): boolean {
  return documents.some((item) => item.status === 'queued' || item.status === 'processing');
}

export function DocumentList({ kbId, title, tabs, action }: { kbId?: string; title?: string; tabs?: React.ReactNode; action?: React.ReactNode }) {
  const org = useOrg();
  const params = useListParams();
  const keyword = params.get('keyword');
  const type = params.get('type');
  const sort = params.get('sort');
  const path = `/orgs/${org.id}/documents${toQuery({ keyword, type, sort, kbId, page: params.page })}`;
  const query = useQuery({
    queryKey: ['documents', path],
    queryFn: () => apiGet<Page<DocumentItem>>(path),
    // keeps the status fresh while the worker is busy
    refetchInterval: (state) => (isWorking(state.state.data?.items ?? []) ? 3000 : false),
  });

  return (
    <>
      <div className={kbId ? 'toolbar kb-toolbar' : 'toolbar'}>
        {title && <h1>{title}</h1>}
        {tabs}
        <div className="page-tabs">
          {TYPES.map((item) => (
            <button key={item.label} type="button" className={type === item.value ? 'active' : undefined} onClick={() => params.setFilter('type', item.value)}>
              {item.label}
            </button>
          ))}
        </div>
        <span className="spacer" />
        <select className="select" aria-label="Sắp xếp" value={sort} onChange={(e) => params.setFilter('sort', e.target.value)}>
          <option value="">Mới nhất</option>
          <option value="oldest">Cũ nhất</option>
          <option value="name">Theo tên</option>
          <option value="size">Lớn nhất</option>
        </select>
        <div className="search-input-wrap">
          <span className="search-input-icon"><Search size={16} /></span>
          <input placeholder="Tìm trong tài liệu..." aria-label="Tìm trong tài liệu" defaultValue={keyword} onChange={(e) => params.setFilter('keyword', e.target.value)} />
        </div>
        {action}
      </div>
      <Loaded query={query}>
        {(data) => (
          <>
            <div className="panel"><DocumentTable documents={data.items} /></div>
            <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
          </>
        )}
      </Loaded>
    </>
  );
}
