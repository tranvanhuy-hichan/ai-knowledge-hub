'use client';

import { UploadCloud, X } from 'lucide-react';
import { useState } from 'react';
import { formatSize } from '@/lib/format';
import { extensionOf, FileBadge } from './FileBadge';

const EXTENSIONS = ['pdf', 'docx', 'xlsx', 'pptx', 'txt', 'md'];

/** Picks several files by dropping or browsing; the browser's own control cannot be translated or styled. */
export function FileDrop({ files, onChange, maxMb }: { files: File[]; onChange: (files: File[]) => void; maxMb?: number }) {
  const [isOver, setOver] = useState(false);
  const [rejected, setRejected] = useState<string[]>([]);

  // dropped files skip the input's "accept", so both ways are checked here
  function add(list: FileList): void {
    const next = [...files];
    const problems: string[] = [];
    for (const file of Array.from(list)) {
      if (!EXTENSIONS.includes(extensionOf(file.name))) {
        problems.push(`${file.name}: định dạng không được hỗ trợ`);
      } else if (maxMb !== undefined && file.size > maxMb * 1024 * 1024) {
        problems.push(`${file.name}: lớn hơn ${maxMb} MB`);
      } else if (!next.some((item) => item.name === file.name && item.size === file.size)) {
        next.push(file);
      }
    }
    setRejected(problems);
    onChange(next);
  }

  return (
    <div className="field">
      <label
        className={isOver ? 'file-drop over' : 'file-drop'}
        onDragOver={(event) => { event.preventDefault(); setOver(true); }}
        onDragLeave={(event) => { if (!event.currentTarget.contains(event.relatedTarget as Node)) { setOver(false); } }}
        onDrop={(event) => { event.preventDefault(); setOver(false); add(event.dataTransfer.files); }}
      >
        <input
          type="file" multiple className="visually-hidden" accept={EXTENSIONS.map((item) => `.${item}`).join(',')}
          onChange={(event) => { if (event.target.files) { add(event.target.files); } event.target.value = ''; }}
        />
        <span className="icon-tile av-0"><UploadCloud size={22} /></span>
        <b>Kéo thả tệp vào đây</b>
        <span className="btn sm soft">Chọn từ máy</span>
        <small>{EXTENSIONS.map((item) => item.toUpperCase()).join(', ')}{maxMb !== undefined && ` · tối đa ${maxMb} MB mỗi tệp`}</small>
      </label>

      {rejected.map((problem) => <span key={problem} className="error">{problem}</span>)}

      {files.length > 0 && (
        <ul className="file-list">
          {files.map((file) => (
            <li key={`${file.name}-${file.size}`}>
              <FileBadge extension={extensionOf(file.name)} small />
              <span className="grow truncate" title={file.name}>{file.name}</span>
              <small className="muted">{formatSize(file.size)}</small>
              <button type="button" className="ghost-icon" aria-label={`Bỏ ${file.name}`} onClick={() => onChange(files.filter((item) => item !== file))}><X size={15} /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
