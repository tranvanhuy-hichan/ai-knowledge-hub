'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Bell, BookCheck, CheckCheck, Library, SquareKanban } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Empty, Loaded, Pagination } from '@/components/ui';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { formatDate, formatDay } from '@/lib/format';
import type { Notice, Page } from '@/lib/types';
import { useNavigation } from '@/components/shell/navigation';

const NOTICE_ICONS: Record<string, typeof Bell> = { share: Library, read: BookCheck, task: SquareKanban };

export function NotificationBell() {
  const org = useOrg();
  const { navigate } = useNavigation();
  const queryClient = useQueryClient();
  const [isOpen, setOpen] = useState(false);
  const [onlyUnread, setOnlyUnread] = useState(false);
  const [page, setPage] = useState(1);
  const base = `/orgs/${org.id}/notifications`;
  const unread = useQuery({ queryKey: ['notifications', 'unread'], queryFn: () => apiGet<{ count: number }>(`${base}/unread`), refetchInterval: 30_000 });
  const list = useQuery({
    queryKey: ['notifications', 'list', onlyUnread, page],
    queryFn: () => apiGet<Page<Notice>>(`${base}?page=${page}&pageSize=10&unread=${onlyUnread}`),
    enabled: isOpen,
    refetchOnMount: 'always',
  });
  const mark = useMutation({
    mutationFn: (id?: string) => apiSend('POST', id ? `${base}/${id}/read` : `${base}/read-all`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['notifications'] }),
  });
  const count = unread.data?.count ?? 0;

  useEffect(() => {
    function closeOnEscape(event: KeyboardEvent): void {
      if (event.key === 'Escape') {
        setOpen(false);
      }
    }
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, []);

  function open(notice: Notice): void {
    setOpen(false);
    if (notice.readAt === null) {
      mark.mutate(notice.id);
    }
    navigate(notice.link);
  }

  function renderList(items: Notice[]) {
    if (items.length === 0) {
      return <Empty text={onlyUnread ? 'Bạn đã đọc hết' : 'Chưa có thông báo'} />;
    }
    let lastDay = '';
    return items.map((notice) => {
      const day = formatDay(notice.createdAt);
      const isNewDay = day !== lastDay;
      lastDay = day;
      const Icon = NOTICE_ICONS[notice.kind] ?? SquareKanban;
      return (
        <div key={notice.id}>
          {isNewDay && <div className="notice-day">{day}</div>}
          <button type="button" className={notice.readAt ? 'notice' : 'notice unread'} onClick={() => open(notice)}>
            <span className={`notice-icon kind-${notice.kind}`}><Icon size={16} /></span>
            <span className="grow">
              <span><b>{notice.actorName}</b> {notice.title}</span>
              <small>{formatDate(notice.createdAt)}</small>
            </span>
            {!notice.readAt && <i className="dot" aria-label="Chưa đọc" />}
          </button>
        </div>
      );
    });
  }

  return (
    <div className="bell-wrap">
      <button type="button" className="btn sm ghost icon-only" aria-label={count > 0 ? `Thông báo, ${count} chưa đọc` : 'Thông báo'} title="Thông báo" aria-expanded={isOpen} onClick={() => setOpen(!isOpen)}>
        <Bell size={18} />
        {count > 0 && <span className="badge">{count > 99 ? '99+' : count}</span>}
      </button>
      {isOpen && (
        <>
          <div className="menu-shade" onClick={() => setOpen(false)} />
          <div className="notices" role="dialog" aria-label="Thông báo">
            <header>
              <h2>Thông báo</h2>
              <button type="button" className="btn sm ghost" disabled={count === 0} onClick={() => mark.mutate(undefined)}><CheckCheck size={14} />Đã đọc hết</button>
            </header>
            <div className="notice-tabs">
              <button type="button" aria-pressed={!onlyUnread} onClick={() => { setOnlyUnread(false); setPage(1); }}>Tất cả</button>
              <button type="button" aria-pressed={onlyUnread} onClick={() => { setOnlyUnread(true); setPage(1); }}>Chưa đọc ({count})</button>
            </div>
            <div className="notice-list"><Loaded query={list}>{(data) => (
              <>
                {renderList(data.items)}
                <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={setPage} />
              </>
            )}</Loaded></div>
          </div>
        </>
      )}
    </div>
  );
}
