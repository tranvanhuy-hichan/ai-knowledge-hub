'use client';

import { useState } from 'react';
import { FormModal } from '@/components/FormModal';
import { apiSend } from '@/lib/api';
import type { ReadState } from '@/lib/types';

export function AskToReadModal({ documentId, candidates, dueDate, onClose }: {
  documentId: string; candidates: ReadState['candidates']; dueDate: string | null; onClose: () => void;
}) {
  const [chosen, setChosen] = useState(() => new Set(candidates.map((person) => person.userId)));

  function toggle(userId: string): void {
    const next = new Set(chosen);
    if (!next.delete(userId)) {
      next.add(userId);
    }
    setChosen(next);
  }

  async function send(form: FormData): Promise<void> {
    if (chosen.size === 0) {
      throw new Error('Hãy chọn ít nhất một người');
    }
    await apiSend('POST', `/documents/${documentId}/reading`, { userIds: [...chosen], dueDate: form.get('dueDate') || null });
  }

  const isAll = chosen.size === candidates.length;
  return (
    <FormModal title="Yêu cầu đọc" submitLabel={`Gửi cho ${chosen.size} người`} onSubmit={send} onClose={onClose}>
      <div className="field">
        <label htmlFor="dueDate">Hạn đọc</label>
        <input className="input" id="dueDate" name="dueDate" type="date" defaultValue={dueDate ?? ''} />
      </div>
      <label className="check-row">
        <input type="checkbox" checked={isAll} onChange={() => setChosen(new Set(isAll ? [] : candidates.map((person) => person.userId)))} />
        <b>Tất cả người được xem tài liệu</b>
      </label>
      <div className="check-list">
        {candidates.map((person) => (
          <label key={person.userId} className="check-row">
            <input type="checkbox" checked={chosen.has(person.userId)} onChange={() => toggle(person.userId)} />
            {person.fullName}
          </label>
        ))}
      </div>
    </FormModal>
  );
}
