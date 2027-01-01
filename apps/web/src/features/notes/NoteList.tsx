'use client';

import { Pin, Plus, Search } from 'lucide-react';
import { Empty, ListSkeleton, Pagination } from '@/components/ui';
import { kbColor } from '@/features/knowledge-bases/colors';
import { formatDay } from '@/lib/format';
import type { Note } from '@/lib/types';
import { toText } from './noteContent';

export function NoteList({ notes, activeId, keyword, isPending, page, pageSize, total, onPage, onSearch, onOpen, onCreate }: {
  notes: Note[]; activeId: string; keyword: string; isPending: boolean;
  page: number; pageSize: number; total: number; onPage: (page: number) => void;
  onSearch: (keyword: string) => void; onOpen: (id: string) => void; onCreate: () => void;
}) {
  return (
    <aside className="note-list">
      <div className="note-list-head">
        <h1>Ghi chú</h1>
        <button type="button" className="btn sm primary" onClick={onCreate}><Plus size={15} />Mới</button>
      </div>
      <div className="search-input-wrap">
        <span className="search-input-icon"><Search size={16} /></span>
        <input placeholder="Tìm ghi chú..." aria-label="Tìm ghi chú" value={keyword} onChange={(event) => onSearch(event.target.value)} />
      </div>
      <div className="note-items">
        {isPending && <ListSkeleton rows={4} />}
        {!isPending && notes.length === 0 && <Empty text={keyword ? 'Không tìm thấy' : 'Chưa có ghi chú'} />}
        {notes.map((note) => (
          <button
            key={note.id} type="button" className={note.id === activeId ? 'note-item active' : 'note-item'} onClick={() => onOpen(note.id)}
            style={note.color ? { borderLeftColor: kbColor(note.color).swatch } : undefined}
          >
            <span className="note-item-title"><b className="truncate">{note.title}</b>{note.isPinned && <Pin size={13} aria-label="Đã ghim" />}</span>
            <span className="truncate">{toText(note.content).slice(0, 120) || 'Chưa có nội dung'}</span>
            <small>{formatDay(note.updatedAt)}</small>
          </button>
        ))}
      </div>
      <Pagination page={page} pageSize={pageSize} total={total} onChange={onPage} />
    </aside>
  );
}
