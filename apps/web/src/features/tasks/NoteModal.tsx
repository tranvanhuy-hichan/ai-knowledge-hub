'use client';

import { FormModal } from '@/components/FormModal';
import { apiSend } from '@/lib/api';
import type { Task, TaskState } from '@/lib/types';
import { stateLabel } from './constants';

/** Some moves need words: a report when finishing, a reason when sending back. */
export function NoteModal({ task, target, onClose }: { task: Task; target: TaskState; onClose: () => void }) {
  const prompt = task.notePrompts[target] ?? '';
  return (
    <FormModal
      title={`Chuyển sang ${stateLabel(target)}`} submitLabel="Gửi" onClose={onClose}
      onSubmit={(form) => apiSend('POST', `/tasks/${task.id}/move`, { state: target, note: form.get('note') })}
    >
      <div className="field">
        <label htmlFor="note">{prompt}</label>
        <textarea className="textarea" id="note" name="note" rows={4} required maxLength={10000} autoFocus />
      </div>
    </FormModal>
  );
}
