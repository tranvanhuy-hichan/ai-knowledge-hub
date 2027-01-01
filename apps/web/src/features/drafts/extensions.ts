import { Table, TableKit } from '@tiptap/extension-table';
import TextAlign from '@tiptap/extension-text-align';
import StarterKit from '@tiptap/starter-kit';

// Header and signature blocks are tables without lines; the attribute also reaches the Word export.
const DocumentTableNode = Table.extend({
  addAttributes() {
    return {
      ...this.parent?.(),
      borderless: {
        default: false,
        parseHTML: (element) => element.getAttribute('data-borderless') === 'true',
        renderHTML: (attributes) => (attributes.borderless ? { 'data-borderless': 'true' } : {}),
      },
    };
  },
});

export const EDITOR_EXTENSIONS = [
  StarterKit.configure({ link: false, code: false, codeBlock: false, heading: { levels: [1, 2, 3] } }),
  TextAlign.configure({ types: ['heading', 'paragraph'] }),
  DocumentTableNode,
  TableKit.configure({ table: false }),
];
