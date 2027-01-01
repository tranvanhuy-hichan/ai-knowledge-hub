'use client';

import { SquarePen, Trash2 } from 'lucide-react';
import { ConfirmButton, Loaded, Pagination } from '@/components/ui';
import { formatDay } from '@/lib/format';
import type { Conversation } from '@/lib/types';
import { RenameButton } from './RenameButton';
import type { useChat } from './useChat';

function periodOf(conversation: Conversation): string {
  const day = formatDay(conversation.updatedAt);
  if (day === 'Hôm nay' || day === 'Hôm qua') {
    return day;
  }
  return 'Trước đó';
}

export function HistoryList({ chat, isOpen, onPick }: { chat: ReturnType<typeof useChat>; isOpen: boolean; onPick: () => void }) {
  function open(id: string): void {
    chat.open(id);
    onPick();
  }

  return (
    <aside className={isOpen ? 'chat-history open' : 'chat-history'}>
      <button type="button" className="new-chat" onClick={() => open('')}><SquarePen size={17} />Cuộc trò chuyện mới</button>
      <Loaded query={chat.history}>
        {(data) => (
          <>
            {data.items.map((item, index) => {
              const period = periodOf(item);
              const startsPeriod = index === 0 || periodOf(data.items[index - 1]) !== period;
              const isActive = item.id === chat.activeId;
              return (
                <div key={item.id}>
                  {startsPeriod && <div className="period">{period}</div>}
                  <div className={isActive ? 'thread active' : 'thread'}>
                    <button type="button" className="thread-title truncate" title={item.title} onClick={() => open(item.id)}>{item.title}</button>
                    {isActive && (
                      <>
                        <RenameButton conversation={item} />
                        <ConfirmButton label="Xóa hội thoại" message="Xóa hội thoại này?" icon={<Trash2 size={15} />} iconOnly className="ghost-icon" onConfirm={chat.remove} />
                      </>
                    )}
                  </div>
                </div>
              );
            })}
            <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={chat.historyPage} />
          </>
        )}
      </Loaded>
    </aside>
  );
}
