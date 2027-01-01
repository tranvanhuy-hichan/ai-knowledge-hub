'use client';

import { ChevronDown, FilePlus2, Search } from 'lucide-react';
import { useEffect, useState } from 'react';
import { FileBadge } from '@/features/documents/FileBadge';
import { formatSize } from '@/lib/format';
import type { DocumentItem } from '@/lib/types';

// typing with or without Vietnamese accents finds the same thing
function fold(text: string): string {
  return text.toLowerCase().replace(/đ/g, 'd').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
}

/** One side of a comparison: empty it invites a choice, filled it shows the document. */
export function DocumentSlot({ label, documents, value, taken, onChoose }: {
  label: string; documents: DocumentItem[]; value: string; taken: string; onChoose: (id: string) => void;
}) {
  const [isOpen, setOpen] = useState(false);
  const [keyword, setKeyword] = useState('');
  const chosen = documents.find((item) => item.id === value);
  const matches = documents.filter((item) => fold(`${item.name} ${item.kbName}`).includes(fold(keyword.trim())));

  useEffect(() => {
    function closeOnEscape(event: KeyboardEvent): void {
      if (event.key === 'Escape') {
        setOpen(false);
      }
    }
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, []);

  function choose(id: string): void {
    onChoose(id);
    setOpen(false);
    setKeyword('');
  }

  return (
    <div className="slot-wrap">
      <span className="slot-label">{label}</span>
      <button type="button" className={chosen ? 'slot filled' : 'slot'} aria-expanded={isOpen} onClick={() => setOpen(!isOpen)}>
        {chosen ? <FileBadge extension={chosen.extension} /> : <span className="icon-tile av-0"><FilePlus2 size={20} /></span>}
        <span className="grow">
          <b className="truncate" title={chosen?.name}>{chosen?.name ?? 'Chọn tài liệu'}</b>
          <small className="truncate">{chosen ? `${chosen.kbName} · ${formatSize(chosen.sizeBytes)}` : 'Bấm để tìm trong các kho của bạn'}</small>
        </span>
        <ChevronDown size={18} />
      </button>
      {isOpen && (
        <>
          <div className="menu-shade" onClick={() => setOpen(false)} />
          <div className="menu slot-menu">
            <div className="search-input-wrap">
              <span className="search-input-icon"><Search size={16} /></span>
              <input autoFocus placeholder="Tìm tài liệu..." aria-label="Tìm tài liệu" value={keyword} onChange={(event) => setKeyword(event.target.value)} />
            </div>
            <div className="slot-list">
              {matches.length === 0 && <p className="menu-empty">Không có tài liệu phù hợp</p>}
              {matches.map((item) => (
                <button key={item.id} type="button" className={item.id === value ? 'menu-item current' : 'menu-item'} disabled={item.id === taken} onClick={() => choose(item.id)}>
                  <FileBadge extension={item.extension} small />
                  <span className="grow">
                    <span className="truncate">{item.name}</span>
                    <small className="truncate">{item.id === taken ? 'Đã chọn ở ô bên kia' : item.kbName}</small>
                  </span>
                </button>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
