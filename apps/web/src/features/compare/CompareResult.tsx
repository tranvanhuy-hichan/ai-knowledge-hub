import Markdown from 'react-markdown';

export interface Comparison { analysis: string; isPartial: boolean; onlyFirst: string[]; onlySecond: string[] }

function Only({ title, lines, tone }: { title: string; lines: string[]; tone: string }) {
  return (
    <div className="panel">
      <div className="panel-head"><h2 className="truncate">Chỉ có trong {title}</h2></div>
      <div className="panel-body col">
        {lines.length === 0 && <span className="muted">Không có.</span>}
        {lines.map((line) => <div key={line} className={`diff-line ${tone}`}>{line}</div>)}
      </div>
    </div>
  );
}

export function CompareResult({ result, firstName, secondName }: { result: Comparison; firstName: string; secondName: string }) {
  return (
    <div className="col">
      <div className="panel">
        <div className="panel-head"><h2>Nhận xét của AI</h2></div>
        <div className="panel-body answer">
          <Markdown disallowedElements={['a', 'img']} unwrapDisallowed>{result.analysis}</Markdown>
          <small className="muted">
            {result.isPartial && 'Tài liệu dài: AI chỉ đọc phần đầu. '}
            AI có thể nhận xét sai, hãy đối chiếu với hai cột bên dưới (so từng câu, chính xác).
          </small>
        </div>
      </div>
      <div className="split even">
        <Only title={firstName} lines={result.onlyFirst} tone="removed" />
        <Only title={secondName} lines={result.onlySecond} tone="added" />
      </div>
    </div>
  );
}
