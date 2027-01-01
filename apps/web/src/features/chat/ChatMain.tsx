'use client';

import { useQuery } from '@tanstack/react-query';
import { Download, PanelLeft } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { Loaded, Pagination } from '@/components/ui';
import { apiGet } from '@/lib/api';
import { Composer } from './Composer';
import { exportChat } from './exportChat';
import { MessageItem } from './MessageItem';
import type { useChat } from './useChat';

export function ChatMain({ chat, onOpenHistory }: { chat: ReturnType<typeof useChat>; onOpenHistory: () => void }) {
  const config = useQuery({ queryKey: ['config'], queryFn: () => apiGet<{ llmModel: string }>('/config') });
  const { pending, messages, conversation } = chat;
  const scroller = useRef<HTMLDivElement>(null);
  const isFresh = chat.activeId === '' && !pending;
  const isAsked = messages.data?.items.some((item) => item.role === 'user' && item.content === pending?.question);

  useEffect(() => {
    scroller.current?.scrollTo({ top: scroller.current.scrollHeight });
  }, [messages.data, pending?.answer]);

  return (
    <section className={isFresh ? 'chat-main fresh' : 'chat-main'}>
      <div className="chat-top">
        <button type="button" className="ghost-icon history-toggle" aria-label="Lịch sử hội thoại" onClick={onOpenHistory}><PanelLeft size={18} /></button>
        <span className="muted small grow">Mô hình: {config.data?.llmModel ?? '…'}</span>
        {chat.activeId && conversation.data && (
          <button type="button" className="btn sm ghost" onClick={() => exportChat(conversation.data.id, conversation.data.title)}><Download size={15} />Xuất</button>
        )}
      </div>

      {isFresh ? (
        <h1 className="greeting">Hôm nay bạn muốn tìm hiểu điều gì?</h1>
      ) : (
        <div className="chat-scroll" ref={scroller}>
          <div className="chat-column">
            {chat.activeId !== '' && (
              <Loaded query={messages}>
                {(data) => (
                  <>
                    <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={chat.setPage} />
                    {data.items.map((message) => <MessageItem key={message.id} {...message} />)}
                  </>
                )}
              </Loaded>
            )}
            {pending && !isAsked && <MessageItem role="user" content={pending.question} />}
            {pending && <MessageItem role="assistant" content={pending.answer || 'Đang tìm trong tài liệu...'} isWriting />}
          </div>
        </div>
      )}

      <div className="chat-bottom">
        {chat.error && <p className="error">{chat.error}</p>}
        <Composer chat={chat} />
        <div className="hint">Câu trả lời do AI tạo từ tài liệu của bạn, hãy kiểm tra lại nguồn.</div>
      </div>
    </section>
  );
}
