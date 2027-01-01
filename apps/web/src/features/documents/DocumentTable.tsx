'use client';

import { Empty } from '@/components/ui';
import { formatDay, formatSize, STATUS_LABELS } from '@/lib/format';
import type { DocumentItem } from '@/lib/types';
import { FileBadge } from './FileBadge';
import { useNavigation } from '@/components/shell/navigation';

export function DocumentTable({ documents }: { documents: DocumentItem[] }) {
  const { navigate } = useNavigation();
  if (documents.length === 0) {
    return <Empty text="Chưa có tài liệu" />;
  }
  return (
    <table className="table clickable">
      <thead><tr><th>Tên tài liệu</th><th className="wide-only">Dung lượng</th><th className="wide-only">Cập nhật</th><th>Trạng thái</th></tr></thead>
      <tbody>
        {documents.map((document) => {
          return (
            <tr
              key={document.id}
              tabIndex={0}
              onClick={() => navigate(`/documents/${document.id}`)}
              onKeyDown={(event) => event.key === 'Enter' && navigate(`/documents/${document.id}`)}
            >
              <td>
                <div className="file">
                  <FileBadge extension={document.extension} />
                  <div><b>{document.name}</b><small>{document.kbName}</small></div>
                </div>
              </td>
              <td className="wide-only num">{formatSize(document.sizeBytes)}</td>
              <td className="wide-only muted">{formatDay(document.createdAt)}</td>
              <td><span className={`status ${document.status}`}>{STATUS_LABELS[document.status]}</span></td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
