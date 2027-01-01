import { X } from 'lucide-react';

export interface Summary { summary: string; isPartial: boolean }

export function SummaryPanel({ result, onClose }: { result: Summary; onClose: () => void }) {
  return (
    <div className="panel summary">
      <div className="panel-head">
        <h2 className="grow">Tóm tắt bằng AI</h2>
        <button type="button" className="btn sm ghost icon-only" aria-label="Đóng tóm tắt" onClick={onClose}><X size={16} /></button>
      </div>
      <div className="panel-body">
        <p>{result.summary}</p>
        <small className="muted">
          {result.isPartial && 'Tài liệu dài: chỉ tóm tắt phần đầu. '}
          Nội dung do AI tạo, hãy đối chiếu với bản gốc.
        </small>
      </div>
    </div>
  );
}
