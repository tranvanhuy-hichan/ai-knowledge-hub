'use client';

import { useQuery } from '@tanstack/react-query';
import { Empty, Loaded, Pagination } from '@/components/ui';
import { useNavigation } from '@/components/shell/navigation';
import { apiGet, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { formatDay } from '@/lib/format';
import type { Page, Reading } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

const dayOf = (date: string | null) => (date === null ? '—' : new Date(date).toLocaleDateString('vi-VN'));

/** What I was asked to read, or what I asked others to read. */
export function ReadingList({ scope }: { scope: 'mine' | 'sent' }) {
  const org = useOrg();
  const params = useListParams();
  const { navigate } = useNavigation();
  const isSent = scope === 'sent';
  const path = `/orgs/${org.id}/readings${toQuery({ scope, page: params.page })}`;
  const query = useQuery({ queryKey: ['readings', path], queryFn: () => apiGet<Page<Reading>>(path), refetchOnMount: 'always' });
  const open = (id: string) => navigate(`/documents/${id}`);

  return (
    <Loaded query={query}>
      {(data) => (
        <>
          {data.items.length === 0 && <Empty text={isSent ? 'Mở một tài liệu rồi bấm "Yêu cầu đọc"' : 'Không có văn bản nào cần đọc'} />}
          {data.items.length > 0 && (
            <div className="panel">
              <table className="table clickable">
                <thead>
                  <tr><th>Văn bản</th><th className="wide-only">{isSent ? 'Ngày gửi' : 'Người yêu cầu'}</th><th className="wide-only">Hạn đọc</th><th>{isSent ? 'Đã đọc' : 'Trạng thái'}</th></tr>
                </thead>
                <tbody>
                  {data.items.map((item) => (
                    <tr key={item.documentId} tabIndex={0} onClick={() => open(item.documentId)} onKeyDown={(event) => event.key === 'Enter' && open(item.documentId)}>
                      <td><b>{item.name}</b></td>
                      <td className="wide-only muted">{isSent ? formatDay(item.createdAt) : item.requestedBy}</td>
                      <td className="wide-only num">{dayOf(item.dueDate)}</td>
                      <td>
                        {isSent && <span className={item.readCount === item.total ? 'status ready' : 'status processing'}>{item.readCount}/{item.total}</span>}
                        {!isSent && <span className={item.readAt ? 'status ready' : 'status processing'}>{item.readAt ? 'Đã đọc' : 'Chưa đọc'}</span>}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
        </>
      )}
    </Loaded>
  );
}
