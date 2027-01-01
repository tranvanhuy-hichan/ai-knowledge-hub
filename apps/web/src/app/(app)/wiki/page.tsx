'use client';

import { useQuery } from '@tanstack/react-query';
import { Search } from 'lucide-react';
import { Empty, Loaded, Pagination } from '@/components/ui';
import { WIKI_KINDS } from '@/features/wiki/kinds';
import { WikiGraph } from '@/features/wiki/WikiGraph';
import { WikiTable } from '@/features/wiki/WikiTable';
import { apiGet, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { Page, WikiRow } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

export default function WikiListPage() {
  const org = useOrg();
  const params = useListParams();
  const keyword = params.get('keyword');
  const kind = params.get('kind');
  const isGraph = params.get('view') === 'graph';
  const path = `/orgs/${org.id}/wiki${toQuery({ keyword, kind, page: params.page, pageSize: 24 })}`;
  // the worker adds pages while documents are being read
  const query = useQuery({ queryKey: ['wiki', path], queryFn: () => apiGet<Page<WikiRow>>(path), refetchInterval: 15_000 });
  const tabs = [{ value: '', label: 'Tất cả' }, ...WIKI_KINDS];

  return (
    <>
      <div className="toolbar">
        <h1>Kho tri thức</h1>
        <div className="page-tabs">
          <button type="button" className={isGraph ? undefined : 'active'} onClick={() => params.setFilter('view', '')}>Danh sách</button>
          <button type="button" className={isGraph ? 'active' : undefined} onClick={() => params.setFilter('view', 'graph')}>Sơ đồ</button>
        </div>
        {!isGraph && (
          <>
            <div className="page-tabs wiki-kinds">
              {tabs.map((item) => (
                <button key={item.label} type="button" className={kind === item.value ? 'active' : undefined} onClick={() => params.setFilter('kind', item.value)}>{item.label}</button>
              ))}
            </div>
            <div className="search-input-wrap grow">
              <span className="search-input-icon"><Search size={16} /></span>
              <input placeholder="Tìm trang..." aria-label="Tìm trong kho tri thức" defaultValue={keyword} onChange={(e) => params.setFilter('keyword', e.target.value)} />
            </div>
          </>
        )}
      </div>
      {isGraph && <WikiGraph />}
      {!isGraph && (
        <Loaded query={query}>
          {(data) => (
            <>
              {data.items.length === 0 && <Empty text={keyword || kind ? 'Không tìm thấy trang' : 'Tải tài liệu lên để tạo kho tri thức'} />}
              {data.items.length > 0 && <WikiTable pages={data.items} />}
              <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
            </>
          )}
        </Loaded>
      )}
    </>
  );
}
