'use client';

import { useQuery } from '@tanstack/react-query';
import { FormModal } from '@/components/FormModal';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg, useSession } from '@/lib/auth';
import type { Member, Page, Task } from '@/lib/types';
import { PRIORITY_LABELS } from './constants';

export function useMembers() {
  const org = useOrg();
  return useQuery({
    queryKey: ['members', org.id, 'all'],
    queryFn: () => apiGet<Page<Member>>(`/orgs/${org.id}/members?pageSize=100`),
  });
}

export function TaskForm({ task, assigneeId, initial, onClose }: {
  task?: Task; assigneeId?: string; initial?: { name: string; description: string }; onClose: () => void;
}) {
  const org = useOrg();
  const { user } = useSession();
  const members = useMembers();
  const isAdmin = org.role !== 'member';

  function save(form: FormData) {
    const body = {
      name: form.get('name'),
      description: form.get('description'),
      priority: form.get('priority'),
      dueDate: form.get('dueDate') || null,
      assigneeId: form.get('assigneeId') || task?.assigneeId || null,
    };
    if (task) {
      return apiSend('PATCH', `/tasks/${task.id}`, body);
    }
    return apiSend('POST', `/orgs/${org.id}/tasks`, body);
  }

  return (
    <FormModal title={task ? 'Sửa công việc' : 'Giao việc'} onSubmit={save} onClose={onClose}>
      <div className="field">
        <label htmlFor="name">Tên công việc</label>
        <input className="input" id="name" name="name" required maxLength={200} defaultValue={task?.name ?? initial?.name} />
      </div>
      <div className="field">
        <label htmlFor="description">Nội dung</label>
        <textarea className="textarea" rows={4} id="description" name="description" maxLength={10000} defaultValue={task?.description ?? initial?.description} />
      </div>
      {isAdmin && members.data && (
        <div className="field">
          <label htmlFor="assigneeId">Người nhận</label>
          <select className="select" id="assigneeId" name="assigneeId" defaultValue={task?.assigneeId ?? assigneeId ?? user.id}>
            {members.data.items.map((member) => <option key={member.userId} value={member.userId}>{member.fullName}</option>)}
          </select>
        </div>
      )}
      <div className="field-row">
        <div className="field">
          <label htmlFor="priority">Mức độ</label>
          <select className="select" id="priority" name="priority" defaultValue={task?.priority ?? 'normal'}>
            {Object.entries(PRIORITY_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </div>
        <div className="field">
          <label htmlFor="dueDate">Hạn xử lý</label>
          <input className="input" type="date" id="dueDate" name="dueDate" defaultValue={task?.dueDate ?? ''} />
        </div>
      </div>
    </FormModal>
  );
}
