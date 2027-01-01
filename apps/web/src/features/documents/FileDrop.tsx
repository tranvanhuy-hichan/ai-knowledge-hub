'use client';

import { FolderUp, UploadCloud, X } from 'lucide-react';
import { useState } from 'react';
import { formatSize } from '@/lib/format';
import { droppedFiles } from './dropped';
import { extensionOf, FileBadge } from './FileBadge';

const EXTENSIONS = ['pdf', 'docx', 'xlsx', 'pptx', 'txt', 'md'];
const MAX_PROBLEMS = 3;

/** Picks files or whole folders by dropping or browsing; the browser's own control cannot be translated or styled. */
export function FileDrop({ files, onChange, maxMb }: { files: File[]; onChange: (files: File[]) => void; maxMb?: number }) {
  const [isOver, setOver] = useState(false);
  const [rejected, setRejected] = useState<string[]>([]);

  // dropped files and folders skip the input's "accept", so every way is checked here
  function add(list: File[]): void {
    const next = [...files];
    const problems: string[] = [];
    for (const file of list) {
      // hidden files and the lock files of Office come with folders; nobody meant to add them
      if (file.name.startsWith('.') || file.name.startsWith('~$')) {
        continue;
      }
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

  function pick(event: React.ChangeEvent<HTMLInputElement>): void {
    add(Array.from(event.target.files ?? []));
    event.target.value = '';
  }

  return (
    <div className="field">
      <div
        className={isOver ? 'file-drop over' : 'file-drop'}
        onDragOver={(event) => { event.preventDefault(); setOver(true); }}
        onDragLeave={(event) => { if (!event.currentTarget.contains(event.relatedTarget as Node)) { setOver(false); } }}
        onDrop={(event) => { event.preventDefault(); setOver(false); droppedFiles(event.dataTransfer).then(add); }}
      >
        <span className="icon-tile av-0"><UploadCloud size={22} /></span>
        <b>Kéo thả tệp hoặc thư mục vào đây</b>
        <div className="file-pickers">
          <label className="btn sm soft">
            Chọn tệp
            <input type="file" multiple className="visually-hidden" accept={EXTENSIONS.map((item) => `.${item}`).join(',')} onChange={pick} />
          </label>
          <label className="btn sm soft">
            <FolderUp size={14} />Chọn thư mục
            {/* not in React's types, but every current browser knows it */}
            <input type="file" multiple className="visually-hidden" {...{ webkitdirectory: '' }} onChange={pick} />
          </label>
        </div>
        <small>{EXTENSIONS.map((item) => item.toUpperCase()).join(', ')}{maxMb !== undefined && ` · tối đa ${maxMb} MB mỗi tệp`}</small>
      </div>

      {rejected.slice(0, MAX_PROBLEMS).map((problem) => <span key={problem} className="error">{problem}</span>)}
      {rejected.length > MAX_PROBLEMS && <span className="error">Còn {rejected.length - MAX_PROBLEMS} tệp khác không được thêm.</span>}

      {files.length > 0 && (
        <ul className="file-list">
          {files.map((file, index) => (
            <li key={`${file.name}-${file.size}-${index}`}>
              <FileBadge extension={extensionOf(file.name)} small />
              <span className="grow truncate" title={file.webkitRelativePath || file.name}>{file.name}</span>
              <small className="muted">{formatSize(file.size)}</small>
              <button type="button" className="ghost-icon" aria-label={`Bỏ ${file.name}`} onClick={() => onChange(files.filter((item) => item !== file))}><X size={15} /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
