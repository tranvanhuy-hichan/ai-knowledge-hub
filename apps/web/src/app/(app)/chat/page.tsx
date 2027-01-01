'use client';

import { useState } from 'react';
import { ChatMain } from '@/features/chat/ChatMain';
import { HistoryList } from '@/features/chat/HistoryList';
import { useChat } from '@/features/chat/useChat';

export default function ChatPage() {
  const chat = useChat();
  const [isHistoryOpen, setHistoryOpen] = useState(false);
  return (
    <div className="chat">
      {isHistoryOpen && <div className="history-shade" onClick={() => setHistoryOpen(false)} />}
      <HistoryList chat={chat} isOpen={isHistoryOpen} onPick={() => setHistoryOpen(false)} />
      <ChatMain chat={chat} onOpenHistory={() => setHistoryOpen(true)} />
    </div>
  );
}
