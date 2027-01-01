'use client';

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { BellRing, Plus, Trash2 } from 'lucide-react';
import { ConfirmButton, Modal } from '@/components/ui';
import { apiSend } from '@/lib/api';
import { formatDate } from '@/lib/format';
import type { ReadState } from '@/lib/types';

export function ReadersModal({ documentId, state, onAdd, onClose }: {
  documentId: string; state: ReadState; onAdd: () => void; onClose: () => void;
}) {
  const queryClient = useQueryClient();
  const remind = useMutation({ mutationFn: () => apiSend('POST', `/documents/${documentId}/reading/remind`) });
  const cancel = useMutation({
    mutationFn: () => apiSend('DELETE', `/documents/${documentId}/reading`),
    onSuccess: () => {
      onClose();
      return queryClient.invalidateQueries();
    },
  });
  const failure = remind.error ?? cancel.error;
  const footer = (
    <>
      <ConfirmButton label="Hủy yêu cầu" icon={<Trash2 size={14} />} message="Hủy yêu cầu đọc và xóa danh sách đã đọc?" className="btn" onConfirm={() => cancel.mutate()} />
      {state.candidates.length > 0 && <button type="button" className="btn" onClick={onAdd}><Plus size={14} />Thêm người</button>}
      {state.total > state.readCount && (
        <button type="button" className="btn primary" disabled={remind.isPending || remind.isSuccess} onClick={() => remind.mutate()}>
          <BellRing size={14} />{remind.isSuccess ? 'Đã nhắc' : 'Nhắc người chưa đọc'}
        </button>
      )}
    </>
  );

  return (
    <Modal title={`${state.readCount}/${state.total} người đã đọc`} onClose={onClose} footer={footer}>
      {state.dueDate && <p className="muted">Hạn đọc {new Date(state.dueDate).toLocaleDateString('vi-VN')}</p>}
      <ul className="read-people">
        {state.recipients.map((person) => (
          <li key={person.userId}>
            <span className="truncate">{person.fullName}</span>
            <span className={person.readAt ? 'status ready' : 'status queued'}>{person.readAt ? formatDate(person.readAt) : 'Chưa đọc'}</span>
          </li>
        ))}
      </ul>
      {failure && <p className="error">{failure.message}</p>}
    </Modal>
  );
}
