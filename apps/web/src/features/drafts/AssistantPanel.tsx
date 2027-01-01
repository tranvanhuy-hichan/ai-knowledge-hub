'use client';

import type { Editor } from '@tiptap/react';
import { Check, FileText, Sparkles, X } from 'lucide-react';
import Link from 'next/link';
import { useRef, useState } from 'react';
import { useOrg } from '@/lib/auth';
import { insertBody, replaceRange } from './insertText';
import { useAiText } from './useAiText';

const ACTIONS = [
  { value: 'formal', label: 'Trang trọng hơn' }, { value: 'shorten', label: 'Rút gọn' },
  { value: 'expand', label: 'Viết chi tiết' }, { value: 'proofread', label: 'Sửa chính tả' },
];
const MAX_SELECTION = 4000;

interface Target { from: number; to: number; original: string }

export function AssistantPanel({ editor, kind, onClose }: { editor: Editor; kind: string; onClose: () => void }) {
  const org = useOrg();
  const ai = useAiText();
  const [request, setRequest] = useState('');
  // null: the text is a new body; otherwise it replaces this part
  const target = useRef<Target | null>(null);
  const [notice, setNotice] = useState('');

  const { from, to } = editor.state.selection;
  const selected = editor.state.doc.textBetween(from, to, '\n');
  const canRewrite = selected.trim() !== '' && selected.length <= MAX_SELECTION && !ai.isWriting;
  const isReady = ai.text !== '' && !ai.isWriting;

  function write(): void {
    target.current = null;
    setNotice('');
    ai.run(`/orgs/${org.id}/drafts/write`, { kind, request });
  }

  function rewrite(action: string): void {
    target.current = { from, to, original: selected };
    setNotice('');
    ai.run(`/orgs/${org.id}/drafts/rewrite`, { action, text: selected });
  }

  function accept(): void {
    const part = target.current;
    if (part === null) {
      insertBody(editor, ai.text);
    } else if (part.to <= editor.state.doc.content.size && editor.state.doc.textBetween(part.from, part.to, '\n') === part.original) {
      replaceRange(editor, part, ai.text);
    } else {
      setNotice('Đoạn đã chọn vừa bị sửa. Hãy chọn lại rồi thử lần nữa.');
      return;
    }
    ai.reset();
  }

  const sources = new Map(ai.sources.map((item) => [item.documentId, item.documentName]));

  return (
    <aside className="ai-panel">
      <div className="ai-head">
        <Sparkles size={16} /><h2>Trợ lý soạn thảo</h2>
        <button type="button" className="ghost-icon" aria-label="Đóng trợ lý" onClick={onClose}><X size={16} /></button>
      </div>
      <form className="col" onSubmit={(event) => { event.preventDefault(); write(); }}>
        <textarea
          className="textarea" rows={4} required maxLength={2000} value={request} aria-label="Yêu cầu viết nội dung"
          placeholder="Nội dung cần viết, ví dụ: nghỉ lễ Quốc khánh, các phòng gửi danh sách trực trước 25/8"
          onChange={(event) => setRequest(event.target.value)}
        />
        <button type="submit" className="btn primary" disabled={ai.isWriting || request.trim() === ''}>Viết nội dung</button>
      </form>
      <b className="ai-label">Sửa đoạn đang chọn</b>
      <div className="ai-actions">
        {ACTIONS.map((action) => (
          <button key={action.value} type="button" className="btn sm" disabled={!canRewrite} onMouseDown={(e) => e.preventDefault()} onClick={() => rewrite(action.value)}>{action.label}</button>
        ))}
      </div>
      {(ai.error || notice) && <span className="error">{ai.error || notice}</span>}
      {(ai.isWriting || ai.text !== '') && (
        <div className="ai-result">{ai.text || 'Đang soạn...'}</div>
      )}
      {isReady && (
        <div className="ai-actions">
          <button type="button" className="btn sm primary" onClick={accept}><Check size={14} />{target.current === null ? 'Chèn vào văn bản' : 'Thay đoạn đã chọn'}</button>
          <button type="button" className="btn sm" onClick={ai.reset}>Bỏ</button>
        </div>
      )}
      {sources.size > 0 && (
        <div className="citations">
          {[...sources].map(([id, name]) => <Link key={id} className="citation" href={`/documents/${id}`} target="_blank"><FileText size={13} />{name}</Link>)}
        </div>
      )}
      <small className="muted">Hãy kiểm tra lại nội dung AI viết trước khi sử dụng.</small>
    </aside>
  );
}
