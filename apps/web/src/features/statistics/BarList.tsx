import Link from 'next/link';
import { Empty } from '@/components/ui';
import { formatSize } from '@/lib/format';
import type { Tally } from './types';

export function BarList({ title, items }: { title: string; items: Tally[] }) {
  const highest = Math.max(1, ...items.map((item) => item.value));
  return (
    <div className="panel">
      <div className="panel-head"><h2>{title}</h2></div>
      <div className="panel-body col">
        {items.length === 0 && <Empty text="Chưa có dữ liệu" />}
        {items.map((item) => (
          <div key={item.documentId ?? item.label} className="bar-row">
            {item.documentId
              ? <Link className="truncate" title={item.label} href={`/documents/${item.documentId}`}>{item.label}</Link>
              : <span className="truncate" title={item.label}>{item.label}</span>}
            <span className="bar" title={item.bytes === undefined ? undefined : formatSize(item.bytes)}><i style={{ width: `${(item.value / highest) * 100}%` }} /></span>
            <b className="num">{item.value}</b>
          </div>
        ))}
      </div>
    </div>
  );
}
