'use client';

import { useQuery } from '@tanstack/react-query';
import { Plus, Search } from 'lucide-react';
import { useState } from 'react';
import { Empty, Loaded, Pagination } from '@/components/ui';
import { KbCard } from '@/features/knowledge-bases/KbCard';
import { KbModal } from '@/features/knowledge-bases/KbModal';
import { apiGet, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { KnowledgeBase, Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

export default function KnowledgeBasesPage() {
  const org = useOrg();
  const params = useListParams();
  const [isCreating, setCreating] = useState(false);
  const keyword = params.get('keyword');
  const shared = params.get('shared');
  const path = `/orgs/${org.id}/knowledge-bases${toQuery({ keyword, shared, page: params.page, pageSize: 21 })}`;
  const query = useQuery({ queryKey: ['knowledge-bases', path], queryFn: () => apiGet<Page<KnowledgeBase>>(path) });

  return (
    <>
      <div className="toolbar">
        <h1>Kho tri thức</h1>
        <div className="page-tabs">
          <button type="button" className={shared ? undefined : 'active'} onClick={() => params.setFilter('shared', '')}>Tất cả</button>
          <button type="button" className={shared ? 'active' : undefined} onClick={() => params.setFilter('shared', 'true')}>Được chia sẻ</button>
        </div>
        <span className="spacer" />
        <div className="search-input-wrap">
          <span className="search-input-icon"><Search size={16} /></span>
          <input placeholder="Lọc kho..." aria-label="Lọc kho tri thức" defaultValue={keyword} onChange={(e) => params.setFilter('keyword', e.target.value)} />
        </div>
        <button type="button" className="btn primary" onClick={() => setCreating(true)}><Plus size={16} />Tạo kho</button>
      </div>
      <Loaded query={query}>
        {(data) => (
          <>
            {data.items.length === 0 && <Empty text="Chưa có kho nào" />}
            <div className="cards">{data.items.map((kb) => <KbCard key={kb.id} kb={kb} />)}</div>
            <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
          </>
        )}
      </Loaded>
      {isCreating && <KbModal onClose={() => setCreating(false)} />}
    </>
  );
}
