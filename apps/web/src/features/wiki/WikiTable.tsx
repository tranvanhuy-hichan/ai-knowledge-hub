'use client';

import Link from 'next/link';
import { useNavigation } from '@/components/shell/navigation';
import { formatDay } from '@/lib/format';
import type { WikiRow } from '@/lib/types';
import { wikiKind } from './kinds';

export function WikiTable({ pages }: { pages: WikiRow[] }) {
  const { navigate } = useNavigation();
  return (
    <div className="panel">
      <table className="table clickable wiki-table">
        <thead>
          <tr><th>Tên</th><th className="wide-only">Loại</th><th className="wide-only">Giới thiệu</th><th>Tài liệu</th><th className="wide-only">Cập nhật</th></tr>
        </thead>
        <tbody>
          {pages.map((page) => {
            const type = wikiKind(page.kind);
            return (
              <tr key={page.id} onClick={() => navigate(`/wiki/${page.id}`)}>
                <td>
                  <div className="file">
                    <span className={`icon-tile ${type.avatar}`}><type.icon size={18} /></span>
                    <Link href={`/wiki/${page.id}`} onClick={(event) => event.stopPropagation()}><b>{page.title}</b></Link>
                  </div>
                </td>
                <td className="wide-only"><span className="tag">{type.label}</span></td>
                <td className="wide-only wiki-about">{page.description || <span className="muted">Chưa có</span>}</td>
                <td className="num">{page.documentCount}</td>
                <td className="wide-only muted">{formatDay(page.updatedAt)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
