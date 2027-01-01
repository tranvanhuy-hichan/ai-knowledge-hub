'use client';

import { EditorContent, useEditor } from '@tiptap/react';
import { Download, FolderInput, Printer, Sparkles } from 'lucide-react';
import { useRef, useState } from 'react';
import { AssistantPanel } from './AssistantPanel';
import { downloadWord } from './exportWord';
import { EDITOR_EXTENSIONS } from './extensions';
import { Ribbon } from './Ribbon';
import { SaveToKbModal } from './SaveToKbModal';
import { SaveStatus } from '@/components/SaveStatus';
import { useAutosave } from './useAutosave';

export interface Draft { id: string; title: string; kind: string; content: string; updatedAt: string }


export function DocEditor({ draft }: { draft: Draft }) {
  const [title, setTitle] = useState(draft.title);
  const [isAssistantOpen, setAssistantOpen] = useState(() => window.innerWidth > 1100);
  const [isSaving, setSavingToKb] = useState(false);
  const [error, setError] = useState('');
  const latest = useRef({ title: draft.title, content: draft.content });
  const autosave = useAutosave(`/drafts/${draft.id}`, () => (latest.current.title.trim() === '' ? null : { ...latest.current }));

  const editor = useEditor({
    extensions: EDITOR_EXTENSIONS,
    content: draft.content,
    immediatelyRender: false,
    shouldRerenderOnTransaction: true,
    editorProps: { attributes: { 'aria-label': 'Nội dung văn bản' } },
    onUpdate: ({ editor: current }) => {
      latest.current.content = current.getHTML();
      autosave.changed();
    },
  });

  function rename(value: string): void {
    setTitle(value);
    latest.current.title = value;
    autosave.changed();
  }

  async function download(): Promise<void> {
    setError('');
    try {
      await downloadWord(title, editor!.getHTML());
    } catch (failure) {
      setError((failure as Error).message);
    }
  }

  if (editor === null) {
    return null;
  }
  return (
    <div className="editor-page">
      <div className="doc-bar">
        <div className="draft-heading">
          <input className="doc-title" value={title} maxLength={200} aria-label="Tên văn bản" onChange={(e) => rename(e.target.value)} />
          <SaveStatus state={autosave.state} />
        </div>
        {error && <span className="error">{error}</span>}
        <span className="spacer" />
        <button type="button" className="btn sm" title="Lưu vào kho tài liệu" onClick={() => setSavingToKb(true)}><FolderInput size={14} /><span>Lưu vào kho</span></button>
        <button type="button" className="btn sm" title="In hoặc lưu PDF" onClick={() => window.print()}><Printer size={14} /><span>In / PDF</span></button>
        <button type="button" className="btn sm" title="Tải tệp Word" onClick={download}><Download size={14} /><span>Word</span></button>
        <button type="button" className="btn sm soft" title="Trợ lý soạn thảo" aria-pressed={isAssistantOpen} onClick={() => setAssistantOpen(!isAssistantOpen)}><Sparkles size={14} /><span>Trợ lý AI</span></button>
      </div>
      <Ribbon editor={editor} />
      <div className="editor-body">
        <div className="paper-scroll"><EditorContent editor={editor} className="paper" /></div>
        {isAssistantOpen && <AssistantPanel editor={editor} kind={draft.kind} onClose={() => setAssistantOpen(false)} />}
      </div>
      {isSaving && <SaveToKbModal title={title} content={editor.getHTML()} onClose={() => setSavingToKb(false)} />}
    </div>
  );
}
