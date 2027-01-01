import { Plus } from 'lucide-react';
import type { Template } from './templates';

const ACCENTS: Record<string, string> = {
  'Thông báo': '#d9601f', 'Công văn': '#2d5fd0', 'Tờ trình': '#0d7e8d', 'Quyết định': '#c22020',
  'Kế hoạch': '#0e7c49', 'Báo cáo': '#5f42e7', 'Biên bản': '#8a5a00',
};

function lines(count: number) {
  return Array.from({ length: count }, (_, index) => <i key={index} />);
}

/** A small drawing of the page a template gives: agency and national title, heading, body, signatures. */
export function TemplateSheet({ template }: { template: Template }) {
  const accent = ACCENTS[template.kind];
  if (accent === undefined) {
    return <span className="template-sheet blank"><Plus size={26} /></span>;
  }
  const Icon = template.icon;
  // minutes are signed by both the secretary and the chair
  const isMinutes = template.kind === 'Biên bản';
  return (
    <span className="template-sheet" style={{ '--accent': accent } as React.CSSProperties} aria-hidden="true">
      <span className="sheet-head"><span>{lines(2)}</span><span>{lines(3)}</span></span>
      <strong>{template.kind}</strong>
      <span className="sheet-body">{lines(5)}</span>
      <span className={isMinutes ? 'sheet-sign both' : 'sheet-sign'}><span>{lines(2)}</span><span>{lines(2)}</span></span>
      <span className="sheet-icon"><Icon size={14} /></span>
    </span>
  );
}
