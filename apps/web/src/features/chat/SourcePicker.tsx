'use client';

import { Library } from 'lucide-react';
import { useState } from 'react';
import type { useChat } from './useChat';

export function SourcePicker({ chat }: { chat: ReturnType<typeof useChat> }) {
  const [isOpen, setOpen] = useState(false);
  const bases = chat.bases.data?.items ?? [];
  const allIds = bases.map((kb) => kb.id);
  const selected = chat.scope.length === 0 ? allIds : chat.scope;
  const label = chat.scope.length === 0 ? 'Tất cả kho' : `${chat.scope.length} kho`;

  function toggle(id: string): void {
    const next = selected.includes(id) ? selected.filter((item) => item !== id) : [...selected, id];
    if (next.length === 0) {
      return; // an empty scope means "everything", so the last box stays ticked
    }
    chat.changeScope(next.length === allIds.length ? [] : next);
  }

  return (
    <div className="menu-wrap">
      {isOpen && <div className="menu-shade" onClick={() => setOpen(false)} />}
      <button type="button" className="btn sm" aria-expanded={isOpen} onClick={() => setOpen(!isOpen)}><Library size={15} />{label}</button>
      {isOpen && (
        <div className="menu source-menu">
          <div className="menu-label">Trả lời từ các kho</div>
          {bases.map((kb) => (
            <label key={kb.id} className="menu-item">
              <input type="checkbox" checked={selected.includes(kb.id)} onChange={() => toggle(kb.id)} />
              <span className="truncate">{kb.name}</span>
            </label>
          ))}
        </div>
      )}
    </div>
  );
}
