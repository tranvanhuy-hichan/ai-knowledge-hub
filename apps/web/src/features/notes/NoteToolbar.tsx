'use client';

import type { Editor } from '@tiptap/react';
import { Bold, Heading2, Italic, List, ListOrdered, Quote, Redo2, Strikethrough, Underline, Undo2 } from 'lucide-react';

export function NoteToolbar({ editor }: { editor: Editor }) {
  const chain = () => editor.chain().focus();
  const tools = [
    { label: 'Tiêu đề mục', icon: Heading2, isActive: editor.isActive('heading'), run: () => chain().toggleHeading({ level: 2 }).run() },
    { label: 'In đậm', icon: Bold, isActive: editor.isActive('bold'), run: () => chain().toggleBold().run() },
    { label: 'In nghiêng', icon: Italic, isActive: editor.isActive('italic'), run: () => chain().toggleItalic().run() },
    { label: 'Gạch chân', icon: Underline, isActive: editor.isActive('underline'), run: () => chain().toggleUnderline().run() },
    { label: 'Gạch ngang chữ', icon: Strikethrough, isActive: editor.isActive('strike'), run: () => chain().toggleStrike().run() },
    { label: 'Danh sách dấu chấm', icon: List, isActive: editor.isActive('bulletList'), run: () => chain().toggleBulletList().run() },
    { label: 'Danh sách đánh số', icon: ListOrdered, isActive: editor.isActive('orderedList'), run: () => chain().toggleOrderedList().run() },
    { label: 'Trích dẫn', icon: Quote, isActive: editor.isActive('blockquote'), run: () => chain().toggleBlockquote().run() },
    { label: 'Hoàn tác', icon: Undo2, run: () => chain().undo().run() },
    { label: 'Làm lại', icon: Redo2, run: () => chain().redo().run() },
  ];
  return (
    <div className="note-tools" role="toolbar" aria-label="Định dạng">
      {tools.map(({ label, icon: Icon, run, isActive }) => (
        <button
          key={label} type="button" className="tool" aria-label={label} title={label} aria-pressed={isActive}
          // keeps the selection in the note while a tool is pressed
          onMouseDown={(event) => event.preventDefault()} onClick={run}
        >
          <Icon size={16} />
        </button>
      ))}
    </div>
  );
}
