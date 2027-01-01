import { FileText, Folder, Lock, Users } from 'lucide-react';
import Link from 'next/link';
import { formatDay } from '@/lib/format';
import type { KnowledgeBase } from '@/lib/types';
import { kbColor } from './colors';

export function KbCard({ kb }: { kb: KnowledgeBase }) {
  const isShared = kb.visibility === 'organization';
  const Visibility = isShared ? Users : Lock;
  return (
    <Link className="card kb-card" href={`/knowledge-bases/${kb.id}`} style={{ '--kb': kbColor(kb.color).swatch } as React.CSSProperties}>
      <div className="kb-head">
        <span className="kb-icon"><Folder size={22} /></span>
        <div className="grow">
          <h3 className="truncate" title={kb.name}>{kb.name}</h3>
          <small><Visibility size={12} />{isShared ? 'Mọi thành viên' : 'Người được chia sẻ'}</small>
        </div>
      </div>
      <p>{kb.description || 'Chưa có mô tả'}</p>
      <div className="kb-foot">
        <span className="kb-count"><FileText size={14} />{kb.documentCount} tài liệu</span>
        <span>{formatDay(kb.createdAt)}</span>
      </div>
    </Link>
  );
}
