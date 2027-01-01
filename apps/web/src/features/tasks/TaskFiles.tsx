'use client';

import { Download, Paperclip, X } from 'lucide-react';
import { extensionOf, FileBadge } from '@/features/documents/FileBadge';
import { apiSend, downloadFile } from '@/lib/api';
import { formatSize } from '@/lib/format';
import type { TaskDetail } from '@/lib/types';

export function TaskFiles({ task, onChange }: { task: TaskDetail; onChange: (work: () => Promise<unknown>) => void }) {
  function upload(file: File): void {
    const body = new FormData();
    body.set('file', file);
    onChange(() => apiSend('POST', `/tasks/${task.id}/files`, body));
  }

  return (
    <section className="col">
      <div className="row">
        <h3 className="grow">Tệp đính kèm</h3>
        <label className="btn sm">
          <Paperclip size={14} />Thêm tệp
          <input type="file" hidden onChange={(e) => { const file = e.target.files?.[0]; if (file) { upload(file); } e.target.value = ''; }} />
        </label>
      </div>
      {task.files.map((file) => (
        <div key={file.id} className="attachment">
          <FileBadge extension={extensionOf(file.name)} small />
          <span className="grow truncate" title={file.name}>{file.name}</span>
          <small className="muted">{formatSize(file.sizeBytes)}</small>
          <button type="button" className="ghost-icon" aria-label={`Tải ${file.name}`} onClick={() => downloadFile(`/tasks/${task.id}/files/${file.id}`, file.name)}><Download size={15} /></button>
          <button type="button" className="ghost-icon" aria-label={`Gỡ ${file.name}`} onClick={() => onChange(() => apiSend('DELETE', `/tasks/${task.id}/files/${file.id}`))}><X size={15} /></button>
        </div>
      ))}
    </section>
  );
}
