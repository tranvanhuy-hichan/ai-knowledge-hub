'use client';

import { EditorContent, useEditor } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import { ArrowLeft, Check, FolderInput, Pin, SquareKanban, Trash2 } from 'lucide-react';
import { useRef, useState } from 'react';
import { ConfirmButton } from '@/components/ui';
import { SaveToKbModal } from '@/features/drafts/SaveToKbModal';
import { SaveStatus } from '@/components/SaveStatus';
import { useAutosave } from '@/features/drafts/useAutosave';
import { KB_COLORS } from '@/features/knowledge-bases/colors';
import { TaskForm } from '@/features/tasks/TaskForm';
import { formatDate } from '@/lib/format';
import type { Note } from '@/lib/types';
import { toHtml, toText } from './noteContent';
import { NoteToolbar } from './NoteToolbar';

const EXTENSIONS = [StarterKit.configure({ link: false, code: false, codeBlock: false, heading: { levels: [2] } })];

type Fields = Pick<Note, 'title' | 'content' | 'isPinned' | 'color'>;

export function NoteEditor({ note, onChange, onDelete, onClose }: {
  note: Note; onChange: (fields: Fields) => void; onDelete: () => void; onClose: () => void;
}) {
  const [fields, setFields] = useState<Fields>({ title: note.title, content: note.content, isPinned: note.isPinned, color: note.color });
  const [dialog, setDialog] = useState<'kb' | 'task' | null>(null);
  const latest = useRef(fields);
  // a note without a title is not sent: the server asks for one
  const autosave = useAutosave(`/notes/${note.id}`, () => (latest.current.title.trim() === '' ? null : { ...latest.current }));

  function change(part: Partial<Fields>): void {
    latest.current = { ...latest.current, ...part };
    setFields(latest.current);
    onChange(latest.current);
    autosave.changed();
  }

  const editor = useEditor({
    extensions: EXTENSIONS,
    content: toHtml(note.content),
    immediatelyRender: false,
    shouldRerenderOnTransaction: true,
    editorProps: { attributes: { 'aria-label': 'Nội dung ghi chú' } },
    onUpdate: ({ editor: current }) => change({ content: current.getHTML() }),
  });

  if (editor === null) {
    return null;
  }
  const words = toText(fields.content).split(/\s+/).filter(Boolean).length;
  return (
    <section className="note-editor">
      <div className="note-bar">
        <button type="button" className="ghost-icon note-back" aria-label="Về danh sách" onClick={onClose}><ArrowLeft size={18} /></button>
        <SaveStatus state={autosave.state} />
        <span className="spacer" />
        <button
          type="button" className="note-act pin" aria-pressed={fields.isPinned} aria-label={fields.isPinned ? 'Bỏ ghim' : 'Ghim'}
          title={fields.isPinned ? 'Bỏ ghim' : 'Ghim lên đầu'} onClick={() => change({ isPinned: !fields.isPinned })}
        >
          <Pin size={16} />
        </button>
        <ConfirmButton label="Xóa" message="Xóa ghi chú này?" icon={<Trash2 size={16} />} iconOnly className="note-act remove" onConfirm={onDelete} />
        <span className="note-divider" />
        <button type="button" className="btn sm soft" title="Lưu vào kho để trợ lý AI tra được" aria-label="Lưu vào kho" onClick={() => setDialog('kb')}><FolderInput size={15} /><span>Lưu vào kho</span></button>
        <button type="button" className="btn sm primary" aria-label="Tạo việc" onClick={() => setDialog('task')}><SquareKanban size={15} /><span>Tạo việc</span></button>
      </div>
      <input className="note-title" value={fields.title} maxLength={200} placeholder="Tiêu đề" aria-label="Tiêu đề" onChange={(event) => change({ title: event.target.value })} />
      <div className="note-meta">
        <span>Sửa {formatDate(note.updatedAt)} · {words} chữ</span>
        <span className="note-colors" role="group" aria-label="Màu ghi chú">
          <button type="button" className="note-color none" aria-label="Không màu" aria-pressed={fields.color === ''} onClick={() => change({ color: '' })} />
          {KB_COLORS.map((color) => (
            <button key={color.value} type="button" className="note-color" style={{ background: color.swatch }} aria-label={color.label} title={color.label} aria-pressed={fields.color === color.value} onClick={() => change({ color: color.value })}>
              {fields.color === color.value && <Check size={11} />}
            </button>
          ))}
        </span>
      </div>
      <NoteToolbar editor={editor} />
      <EditorContent editor={editor} className="note-paper" />
      {dialog === 'kb' && <SaveToKbModal title={fields.title} content={editor.getHTML()} onClose={() => setDialog(null)} />}
      {dialog === 'task' && <TaskForm initial={{ name: fields.title, description: toText(editor.getHTML()).slice(0, 10_000) }} onClose={() => setDialog(null)} />}
    </section>
  );
}
