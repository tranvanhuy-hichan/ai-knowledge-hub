'use client';

import { ArrowUp, FileText, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { SourcePicker } from './SourcePicker';
import type { useChat } from './useChat';

const MAX_HEIGHT = 200;

export function Composer({ chat }: { chat: ReturnType<typeof useChat> }) {
  const [text, setText] = useState('');
  const box = useRef<HTMLTextAreaElement>(null);

  // the box grows with what is typed
  useEffect(() => {
    const element = box.current;
    if (element === null) {
      return;
    }
    element.style.height = 'auto';
    element.style.height = `${Math.min(element.scrollHeight, MAX_HEIGHT)}px`;
  }, [text]);

  function submit(): void {
    const question = text.trim();
    if (question === '' || chat.isBusy) {
      return;
    }
    setText('');
    chat.send(question);
  }

  return (
    <form className="composer" onSubmit={(event) => { event.preventDefault(); submit(); }}>
      <textarea
        ref={box} rows={1} value={text} maxLength={2000} placeholder="Hỏi bất cứ điều gì về tài liệu..." aria-label="Câu hỏi"
        onChange={(event) => setText(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
            event.preventDefault();
            submit();
          }
        }}
      />
      <div className="composer-tools">
        {chat.documentName ? (
          <span className="tag accent doc-scope">
            <FileText size={13} /><span className="truncate">{chat.documentName}</span>
            <button type="button" className="ghost-icon" aria-label="Bỏ giới hạn tài liệu" onClick={chat.clearDocument}><X size={13} /></button>
          </span>
        ) : <SourcePicker chat={chat} />}
        <span className="grow" />
        <button type="submit" className="send" aria-label="Gửi" disabled={chat.isBusy || text.trim() === ''}><ArrowUp size={18} /></button>
      </div>
    </form>
  );
}
