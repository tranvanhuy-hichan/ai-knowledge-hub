'use client';

import { useQuery } from '@tanstack/react-query';
import { Loaded, Pagination } from '@/components/ui';
import { ACTIVITY_KINDS, Timeline } from '@/features/activity/Timeline';
import { useMembers } from '@/features/tasks/TaskForm';
import { apiGet, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { Activity, Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

export default function ActivityPage() {
  const org = useOrg();
  const params = useListParams();
  const members = useMembers();
  const kind = params.get('kind');
  const person = params.get('person');
  const path = `/orgs/${org.id}/activity${toQuery({ kind, person, page: params.page, pageSize: 30 })}`;
  const query = useQuery({ queryKey: ['activity', path], queryFn: () => apiGet<Page<Activity>>(path) });

  return (
    <>
      <div className="toolbar">
        <h1>Nhật ký</h1>
        <div className="page-tabs">
          {ACTIVITY_KINDS.map((item) => (
            <button key={item.label} type="button" className={kind === item.value ? 'active' : undefined} onClick={() => params.setFilter('kind', item.value)}>{item.label}</button>
          ))}
        </div>
        <span className="spacer" />
        <select className="select" aria-label="Người thực hiện" value={person} onChange={(e) => params.setFilter('person', e.target.value)}>
          <option value="">Mọi người</option>
          {members.data?.items.map((member) => <option key={member.userId} value={member.userId}>{member.fullName}</option>)}
        </select>
      </div>
      <Loaded query={query}>
        {(data) => (
          <>
            <Timeline items={data.items} />
            <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
          </>
        )}
      </Loaded>
    </>
  );
}
