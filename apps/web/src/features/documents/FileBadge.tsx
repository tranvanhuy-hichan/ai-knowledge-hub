import { AlignLeft, File, FileCode, FileSpreadsheet, FileText, Image, Presentation, type LucideIcon } from 'lucide-react';

const TYPES: Record<string, { icon: LucideIcon; label: string; kind: string }> = {
  pdf: { icon: FileText, label: 'PDF', kind: 'pdf' },
  docx: { icon: FileText, label: 'DOC', kind: 'doc' },
  xlsx: { icon: FileSpreadsheet, label: 'XLS', kind: 'xls' },
  pptx: { icon: Presentation, label: 'PPT', kind: 'ppt' },
  txt: { icon: AlignLeft, label: 'TXT', kind: 'txt' },
  md: { icon: FileCode, label: 'MD', kind: 'md' },
  png: { icon: Image, label: 'ẢNH', kind: 'img' },
  jpg: { icon: Image, label: 'ẢNH', kind: 'img' },
};

export function extensionOf(name: string): string {
  return name.includes('.') ? name.slice(name.lastIndexOf('.') + 1).toLowerCase() : '';
}

/** A file's type at a glance: its own icon, colour and short name. */
export function FileBadge({ extension, small }: { extension: string; small?: boolean }) {
  const type = TYPES[extension] ?? { icon: File, label: 'TỆP', kind: 'txt' };
  const Icon = type.icon;
  return (
    <span className={small ? `file-badge small ${type.kind}` : `file-badge ${type.kind}`}>
      <Icon size={small ? 13 : 17} />
      <em>{type.label}</em>
    </span>
  );
}
