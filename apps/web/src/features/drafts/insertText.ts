import type { Editor } from '@tiptap/react';
import { BODY_MARK } from './templates';

// The model's words are inserted as text nodes, never as HTML.
function toLines(text: string): string[] {
  const lines = text.split('\n').map((line) => line.replaceAll('**', '').replace(/^#+\s*/, '').trim());
  return lines.filter((line) => line !== '');
}

function toParagraphs(lines: string[]) {
  return lines.map((line) => ({ type: 'paragraph', attrs: { textAlign: 'justify' }, content: [{ type: 'text', text: line }] }));
}

function findBodyMark(editor: Editor): { from: number; to: number } | null {
  let found: { from: number; to: number } | null = null;
  editor.state.doc.descendants((node, position) => {
    if (node.type.name === 'paragraph' && node.textContent === BODY_MARK) {
      found = { from: position, to: position + node.nodeSize };
    }
  });
  return found;
}

/** Puts the body where the template left room for it, otherwise at the cursor. */
export function insertBody(editor: Editor, text: string): void {
  const paragraphs = toParagraphs(toLines(text));
  const place = findBodyMark(editor) ?? editor.state.selection.to;
  editor.chain().focus().insertContentAt(place, paragraphs).run();
}

export function replaceRange(editor: Editor, range: { from: number; to: number }, text: string): void {
  const lines = toLines(text);
  const content = lines.length === 1 ? { type: 'text', text: lines[0] } : toParagraphs(lines);
  editor.chain().focus().insertContentAt(range, content).run();
}
