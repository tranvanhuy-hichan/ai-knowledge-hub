'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Pencil, SendHorizontal, Trash2, X } from 'lucide-react';
import { useState } from 'react';
import { ConfirmButton, Loaded } from '@/components/ui';
import { apiGet, apiSend } from '@/lib/api';
import { avatarClass, formatDate, initials } from '@/lib/format';
import type { TaskDetail, TaskState } from '@/lib/types';
import { formatDue, isOverdue, PRIORITY_LABELS, stateLabel } from './constants';
import { ProgressForm } from './ProgressForm';
import { Progress } from './TaskCard';
import { TaskFiles } from './TaskFiles';

const KIND_LABELS = { created: 'tạo công việc', moved: 'chuyển trạng thái', progress: 'cập nhật tiến độ', comment: 'trao đổi' };

export function TaskDrawer({ taskId, onClose, onEdit, onMove }: {
  taskId: string;
  onClose: () => void;
  onEdit: (task: TaskDetail) => void;
  onMove: (task: TaskDetail, target: TaskState) => void;
}) {
  const queryClient = useQueryClient();
  const [comment, setComment] = useState('');
  const query = useQuery({ queryKey: ['tasks', 'detail', taskId], queryFn: () => apiGet<TaskDetail>(`/tasks/${taskId}`) });
  const change = useMutation({
    mutationFn: (work: () => Promise<unknown>) => work(),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['tasks'] }),
  });
  const send = (path: string, body: unknown) => change.mutate(() => apiSend('POST', `/tasks/${taskId}${path}`, body));

  function remove(): void {
    change.mutate(async () => {
      await apiSend('DELETE', `/tasks/${taskId}`);
      onClose();
    });
  }

  return (
    <>
      <div className="drawer-shade" onClick={onClose} />
      <aside className="drawer" role="dialog" aria-label="Chi tiết công việc">
        <Loaded query={query}>
          {(task) => (
            <>
              <header className="drawer-head">
                <span className={`state-pill ${task.state}`}>{stateLabel(task.state)}</span>
                <span className="grow" />
                {task.canEdit && (
                  <>
                    <button type="button" className="ghost-icon" aria-label="Sửa" title="Sửa" onClick={() => onEdit(task)}><Pencil size={16} /></button>
                    <ConfirmButton label="Xóa" message="Xóa công việc này cùng tệp đính kèm?" icon={<Trash2 size={16} />} iconOnly className="ghost-icon" onConfirm={remove} />
                  </>
                )}
                <button type="button" className="ghost-icon" aria-label="Đóng" onClick={onClose}><X size={18} /></button>
              </header>
              <div className="drawer-body">
                <h2>{task.name}</h2>
                <dl className="facts">
                  <dt>Người giao</dt><dd>{task.creatorName}</dd>
                  <dt>Người nhận</dt><dd>{task.assigneeName || 'Chưa giao'}</dd>
                  <dt>Mức độ</dt><dd>{PRIORITY_LABELS[task.priority]}</dd>
                  <dt>Hạn xử lý</dt><dd className={isOverdue(task) ? 'error' : undefined}>{task.dueDate ? formatDue(task.dueDate) : 'Không có'}</dd>
                </dl>
                {task.description && <p className="task-text">{task.description}</p>}
                {change.isError && <p className="error">{change.error.message}</p>}
                {task.moves.length > 0 && (
                  <div className="move-row">
                    {task.moves.map((target) => (
                      <button key={target} type="button" className="btn sm" disabled={change.isPending} onClick={() => onMove(task, target)}>Sang {stateLabel(target)}</button>
                    ))}
                  </div>
                )}
                <section className="col">
                  <h3>Tiến độ</h3>
                  {task.moves.length > 0 && (task.state === 'todo' || task.state === 'doing')
                    ? <ProgressForm key={task.progress} task={task} isSaving={change.isPending} onSave={(progress, note) => send('/progress', { progress, note })} />
                    : <Progress value={task.progress} />}
                </section>
                <TaskFiles task={task} onChange={change.mutate} />
                <section className="col">
                  <h3>Lịch sử và trao đổi</h3>
                  <form className="row" onSubmit={(event) => { event.preventDefault(); send('/comments', { content: comment }); setComment(''); }}>
                    <input className="input" value={comment} maxLength={10000} placeholder="Viết trao đổi..." aria-label="Trao đổi" onChange={(e) => setComment(e.target.value)} />
                    <button type="submit" className="btn icon-only primary" aria-label="Gửi" disabled={comment.trim() === ''}><SendHorizontal size={16} /></button>
                  </form>
                  <ol className="history">
                    {task.history.map((item) => (
                      <li key={item.id}>
                        <span className={`avatar xs ${avatarClass(item.userName)}`}>{initials(item.userName)}</span>
                        <div>
                          <b>{item.userName}</b> <span className="muted">{KIND_LABELS[item.kind]}{item.progress !== null && ` ${item.progress}%`}</span>
                          {item.content && <p>{item.content}</p>}
                          <small className="muted">{formatDate(item.createdAt)}</small>
                        </div>
                      </li>
                    ))}
                  </ol>
                </section>
              </div>
            </>
          )}
        </Loaded>
      </aside>
    </>
  );
}
