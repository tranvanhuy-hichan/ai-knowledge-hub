'use client';

import { useQuery } from '@tanstack/react-query';
import { Folder, MessageSquare, PenLine } from 'lucide-react';
import Link from 'next/link';
import { Empty, ListSkeleton, Loaded, PanelHead } from '@/components/ui';
import { DocumentTable } from '@/features/documents/DocumentTable';
import { ActivityList } from '@/features/home/ActivityList';
import { Hero } from '@/features/home/Hero';
import { LinkPanel } from '@/features/home/LinkPanel';
import { QuickActions } from '@/features/home/QuickActions';
import { TaskPanel } from '@/features/home/TaskPanel';
import { useDashboard } from '@/features/home/useDashboard';
import { kbTile } from '@/features/knowledge-bases/colors';
import { TrendChart } from '@/features/statistics/TrendChart';
import type { Statistics } from '@/features/statistics/types';
import { apiGet } from '@/lib/api';
import { useOrg, useSession } from '@/lib/auth';
import type { Conversation, KnowledgeBase, Page, Task } from '@/lib/types';

function useList<T>(key: string, path: string) {
  const query = useQuery({ queryKey: [key, 'home', path], queryFn: () => apiGet<Page<T>>(path), refetchOnMount: 'always' });
  return { items: query.data?.items ?? [], isPending: query.isPending };
}

export default function HomePage() {
  const org = useOrg();
  const { user } = useSession();
  const dashboard = useDashboard();
  const statistics = useQuery({ queryKey: ['statistics', org.id, 30], queryFn: () => apiGet<Statistics>(`/orgs/${org.id}/statistics?days=30`) });
  const base = `/orgs/${org.id}`;
  const mineList = useList<Task>('tasks', `${base}/tasks?assignee=${user.id}&pageSize=100`);
  const inReviewList = useList<Task>('tasks', `${base}/tasks?state=review&pageSize=100`);
  const draftsList = useList<{ id: string; title: string; updatedAt: string }>('drafts', `${base}/drafts?pageSize=4`);
  const chatsList = useList<Conversation>('conversations', `${base}/conversations?pageSize=4`);
  const basesList = useList<KnowledgeBase>('knowledge-bases', `${base}/knowledge-bases?pageSize=5`);

  const mine = mineList.items;
  const inReview = inReviewList.items;
  const drafts = draftsList.items;
  const chats = chatsList.items;
  const bases = basesList.items;

  const open = mine.filter((task) => task.state !== 'done');
  // waiting for this person to accept: someone else did the work and reported it
  const toApprove = inReview.filter((task) => task.moves.includes('done') && task.assigneeId !== user.id);
  const notes: string[] = [];
  if (open.length > 0) {
    notes.push(`${open.length} việc đang mở`);
  }
  if (toApprove.length > 0) {
    notes.push(`${toApprove.length} việc chờ bạn duyệt`);
  }
  const firstName = user.fullName.trim().split(/\s+/).pop() ?? '';

  return (
    <div className="home">
      <Hero name={firstName} summary={notes.join(', ')} />
      <QuickActions />
      <TrendChart title="Tài liệu mới" unit="tài liệu" field="documents" series={statistics.data?.series ?? []} bucket={statistics.data?.bucket ?? 'day'} color="#5f42e7" />
      <div className="home-columns">
        <div>
          {toApprove.length > 0 && <TaskPanel title="Chờ bạn duyệt" tasks={toApprove} emptyText="" />}
          <TaskPanel title="Việc của tôi" isPending={mineList.isPending} tasks={open} emptyText="Bạn không có việc nào đang mở" />
          <div className="home-pair">
            <LinkPanel
              title="Văn bản đang soạn" isPending={draftsList.isPending} allHref="/drafts" icon={PenLine} emptyText="Chưa có văn bản nào"
              rows={drafts.map((draft) => ({ id: draft.id, href: `/drafts/${draft.id}`, title: draft.title, note: draft.updatedAt }))}
            />
            <LinkPanel
              title="Hội thoại gần đây" isPending={chatsList.isPending} allHref="/chat" icon={MessageSquare} emptyText="Chưa có hội thoại nào"
              rows={chats.map((chat) => ({ id: chat.id, href: `/chat?c=${chat.id}`, title: chat.title, note: chat.updatedAt }))}
            />
          </div>
          <section className="panel">
            <PanelHead title="Tài liệu gần đây" href="/documents" />
            <Loaded query={dashboard}>{(data) => <DocumentTable documents={data.recentDocuments} />}</Loaded>
          </section>
        </div>
        <div>
          <section className="panel">
            <PanelHead title="Kho tài liệu" href="/knowledge-bases" />
            {basesList.isPending && <ListSkeleton rows={3} />}
            {!basesList.isPending && bases.length === 0 && <Empty text="Chưa có kho nào" />}
            {bases.map((kb) => (
              <Link key={kb.id} className="row-link" href={`/knowledge-bases/${kb.id}`}>
                <span className={`icon-tile ${kbTile(kb.color)}`}><Folder size={16} /></span>
                <span className="grow truncate" title={kb.name}>{kb.name}</span>
                <small>{kb.documentCount} tài liệu</small>
              </Link>
            ))}
          </section>
          <section className="panel">
            <PanelHead title="Hoạt động gần đây" href="/activity" />
            <Loaded query={dashboard}>{(data) => <ActivityList activity={data.activity} />}</Loaded>
          </section>
        </div>
      </div>
    </div>
  );
}
