'use client';

import { useState } from 'react';
import type { TaskDetail } from '@/lib/types';

/** Progress only goes forward, and every step says what was done. */
export function ProgressForm({ task, isSaving, onSave }: {
  task: TaskDetail; isSaving: boolean; onSave: (progress: number, note: string) => void;
}) {
  const [value, setValue] = useState(task.progress);
  const [note, setNote] = useState('');
  const hasChange = value > task.progress;

  return (
    <form className="col" onSubmit={(event) => { event.preventDefault(); onSave(value, note); }}>
      <label className="slider">
        <input type="range" min={0} max={100} step={5} value={value} aria-label="Tiến độ" onChange={(e) => setValue(Math.max(task.progress, e.target.valueAsNumber))} />
        <b className="num">{value}%</b>
      </label>
      {!hasChange && <small className="muted">Kéo thanh sang phải để cập nhật tiến độ.</small>}
      {hasChange && (
        <>
          <textarea className="textarea" rows={2} required maxLength={10000} value={note} aria-label="Công việc đã làm" placeholder="Đã làm được gì?" onChange={(e) => setNote(e.target.value)} />
          <button type="submit" className="btn sm primary" disabled={isSaving || note.trim() === ''}>Lưu tiến độ</button>
        </>
      )}
    </form>
  );
}
