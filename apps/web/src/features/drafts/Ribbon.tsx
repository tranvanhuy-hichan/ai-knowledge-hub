'use client';

import type { Editor } from '@tiptap/react';
import {
  AlignCenter, AlignJustify, AlignLeft, AlignRight, Bold, Columns3, Italic, List, ListOrdered, Minus,
  Redo2, Rows3, Strikethrough, Table, Trash2, Underline, Undo2, type LucideIcon,
} from 'lucide-react';

interface Tool { label: string; icon: LucideIcon; run: () => void; isActive?: boolean; isDisabled?: boolean }

function Group({ tools }: { tools: Tool[] }) {
  return (
    <span className="ribbon-group">
      {tools.map(({ label, icon: Icon, run, isActive, isDisabled }) => (
        <button
          key={label} type="button" className="tool" aria-label={label} title={label}
          aria-pressed={isActive} disabled={isDisabled}
          // keeps the selection in the page while a tool is pressed
          onMouseDown={(event) => event.preventDefault()}
          onClick={run}
        >
          <Icon size={16} />
        </button>
      ))}
    </span>
  );
}

function currentStyle(editor: Editor): string {
  for (const level of [1, 2, 3]) {
    if (editor.isActive('heading', { level })) {
      return String(level);
    }
  }
  return '0';
}

export function Ribbon({ editor }: { editor: Editor }) {
  const chain = () => editor.chain().focus();
  const align = (value: string, label: string, icon: LucideIcon): Tool => ({
    label, icon, isActive: editor.isActive({ textAlign: value }), run: () => chain().setTextAlign(value).run(),
  });

  function setStyle(value: string): void {
    if (value === '0') {
      chain().setParagraph().run();
      return;
    }
    chain().setHeading({ level: Number(value) as 1 | 2 | 3 }).run();
  }

  const tableTools: Tool[] = [{ label: 'Chèn bảng', icon: Table, run: () => chain().insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run() }];
  if (editor.isActive('table')) {
    tableTools.push(
      { label: 'Thêm dòng', icon: Rows3, run: () => chain().addRowAfter().run() },
      { label: 'Thêm cột', icon: Columns3, run: () => chain().addColumnAfter().run() },
      { label: 'Xóa bảng', icon: Trash2, run: () => chain().deleteTable().run() },
    );
  }

  return (
    <div className="ribbon" role="toolbar" aria-label="Định dạng">
      <Group tools={[
        { label: 'Hoàn tác', icon: Undo2, run: () => chain().undo().run(), isDisabled: !editor.can().undo() },
        { label: 'Làm lại', icon: Redo2, run: () => chain().redo().run(), isDisabled: !editor.can().redo() },
      ]} />
      <select className="select" aria-label="Kiểu đoạn" value={currentStyle(editor)} onChange={(e) => setStyle(e.target.value)}>
        <option value="0">Nội dung</option>
        <option value="1">Tiêu đề 1</option>
        <option value="2">Tiêu đề 2</option>
        <option value="3">Tiêu đề 3</option>
      </select>
      <Group tools={[
        { label: 'In đậm', icon: Bold, isActive: editor.isActive('bold'), run: () => chain().toggleBold().run() },
        { label: 'In nghiêng', icon: Italic, isActive: editor.isActive('italic'), run: () => chain().toggleItalic().run() },
        { label: 'Gạch chân', icon: Underline, isActive: editor.isActive('underline'), run: () => chain().toggleUnderline().run() },
        { label: 'Gạch ngang chữ', icon: Strikethrough, isActive: editor.isActive('strike'), run: () => chain().toggleStrike().run() },
      ]} />
      <Group tools={[
        align('left', 'Căn trái', AlignLeft), align('center', 'Căn giữa', AlignCenter),
        align('right', 'Căn phải', AlignRight), align('justify', 'Căn đều', AlignJustify),
      ]} />
      <Group tools={[
        { label: 'Danh sách dấu chấm', icon: List, isActive: editor.isActive('bulletList'), run: () => chain().toggleBulletList().run() },
        { label: 'Danh sách đánh số', icon: ListOrdered, isActive: editor.isActive('orderedList'), run: () => chain().toggleOrderedList().run() },
        { label: 'Đường kẻ ngang', icon: Minus, run: () => chain().setHorizontalRule().run() },
      ]} />
      <Group tools={tableTools} />
    </div>
  );
}
