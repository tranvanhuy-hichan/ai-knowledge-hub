'use client';

import { useMutation, useQueries, useQueryClient } from '@tanstack/react-query';
import { Plus, Search } from 'lucide-react';
import { useState } from 'react';
import { Board, type ColumnData } from '@/features/tasks/Board';
import { COLUMNS } from '@/features/tasks/constants';
import { NoteModal } from '@/features/tasks/NoteModal';
import { TaskDrawer } from '@/features/tasks/TaskDrawer';
import { TaskForm, useMembers } from '@/features/tasks/TaskForm';
import { apiGet, apiSend, toQuery } from '@/lib/api';
import { useOrg, useSession } from '@/lib/auth';
import type { Page, Task, TaskState } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

const PAGE_SIZE = 10;

export default function TasksPage() {
  const org = useOrg();
  const { user } = useSession();
  const params = useListParams();
  const queryClient = useQueryClient();
  const members = useMembers();
  const [form, setForm] = useState<Task | 'new' | null>(null);
  const [asking, setAsking] = useState<{ task: Task; target: TaskState } | null>(null);
  const keyword = params.get('keyword');
  const assignee = params.get('assignee');
  const openId = params.get('task');
  const [pages, setPages] = useState<Partial<Record<TaskState, number>>>({});

  function filter(name: string, value: string): void {
    setPages({});
    params.setFilter(name, value);
  }

  const queries = useQueries({
    queries: COLUMNS.map((column) => {
      const path = `/orgs/${org.id}/tasks${toQuery({ state: column.state, keyword, assignee, page: pages[column.state], pageSize: PAGE_SIZE })}`;
      return { queryKey: ['tasks', path], queryFn: () => apiGet<Page<Task>>(path), refetchInterval: 30_000 };
    }),
  });
  const move = useMutation({
    mutationFn: ({ task, target }: { task: Task; target: TaskState }) => apiSend('POST', `/tasks/${task.id}/move`, { state: target }),
    // the card stays in its new column until the server has answered
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['tasks'] }),
  });

  const columns = {} as Record<TaskState, ColumnData>;
  for (const [index, column] of COLUMNS.entries()) {
    const query = queries[index];
    columns[column.state] = { items: query.data?.items ?? [], total: query.data?.total ?? 0, isPending: query.isPending, page: query.data?.page ?? 1, pageSize: PAGE_SIZE };
  }
  const moving = move.isPending ? move.variables : undefined;
  if (moving) {
    // the fresh lists may already contain the card, so it is taken out everywhere first
    for (const column of COLUMNS) {
      const data = columns[column.state];
      const items = data.items.filter((task) => task.id !== moving.task.id);
      columns[column.state] = { ...data, items, total: data.total - (data.items.length - items.length) };
    }
    const to = columns[moving.target];
    columns[moving.target] = { ...to, items: [{ ...moving.task, state: moving.target, moves: [] }, ...to.items], total: to.total + 1 };
  }

  function requestMove(task: Task, target: TaskState): void {
    if (task.notePrompts[target]) {
      setAsking({ task, target });
      return;
    }
    move.mutate({ task, target });
  }

  const failure = move.error ?? queries.find((query) => query.error)?.error;
  return (
    <>
      <div className="toolbar">
        <h1>Công việc</h1>
        <span className="spacer" />
        <select className="select" aria-label="Người nhận" value={assignee} onChange={(e) => filter('assignee', e.target.value)}>
          <option value="">Tất cả việc</option>
          <option value={user.id}>Việc của tôi</option>
          {org.role !== 'member' && members.data?.items.filter((member) => member.userId !== user.id).map((member) => (
            <option key={member.userId} value={member.userId}>{member.fullName}</option>
          ))}
        </select>
        <div className="search-input-wrap">
          <span className="search-input-icon"><Search size={16} /></span>
          <input placeholder="Tìm công việc..." aria-label="Tìm công việc" defaultValue={keyword} onChange={(e) => filter('keyword', e.target.value)} />
        </div>
        <button type="button" className="btn primary" onClick={() => setForm('new')}><Plus size={16} />{org.role === 'member' ? 'Thêm việc' : 'Giao việc'}</button>
      </div>
      {failure && <p className="error">{failure.message}</p>}
      <Board columns={columns} onOpen={(id) => params.setFilter('task', id)} onMove={requestMove}
        onPage={(state, page) => setPages((current) => ({ ...current, [state]: page }))} />
      {openId && <TaskDrawer taskId={openId} onClose={() => params.setFilter('task', '')} onEdit={setForm} onMove={requestMove} />}
      {form !== null && <TaskForm task={form === 'new' ? undefined : form} assigneeId={assignee || undefined} onClose={() => setForm(null)} />}
      {asking && <NoteModal {...asking} onClose={() => setAsking(null)} />}
    </>
  );
}
