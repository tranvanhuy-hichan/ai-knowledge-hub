'use client';

import { Pencil } from 'lucide-react';
import { useState } from 'react';
import { FormModal } from '@/components/FormModal';
import { apiSend } from '@/lib/api';
import type { Conversation } from '@/lib/types';

export function RenameButton({ conversation }: { conversation: Conversation }) {
  const [isOpen, setOpen] = useState(false);
  return (
    <>
      <button type="button" className="ghost-icon" aria-label="Đổi tên" title="Đổi tên" onClick={() => setOpen(true)}><Pencil size={15} /></button>
      {isOpen && (
        <FormModal
          title="Đổi tên hội thoại"
          onClose={() => setOpen(false)}
          onSubmit={(form) => apiSend('PATCH', `/conversations/${conversation.id}`, { title: form.get('title'), kbIds: conversation.kbIds })}
        >
          <div className="field">
            <label htmlFor="title">Tên hội thoại</label>
            <input className="input" id="title" name="title" required maxLength={200} defaultValue={conversation.title} />
          </div>
        </FormModal>
      )}
    </>
  );
}
