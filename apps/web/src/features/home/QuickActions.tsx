'use client';

import { GitCompare, PenLine, Sparkles, SquareKanban, Upload } from 'lucide-react';
import Link from 'next/link';
import { useState } from 'react';
import { UploadModal } from '@/features/documents/UploadModal';

const LINKS = [
  { href: '/drafts', label: 'Soạn văn bản', icon: PenLine, color: 'av-7' },
  { href: '/chat', label: 'Hỏi đáp AI', icon: Sparkles, color: 'av-3' },
  { href: '/compare', label: 'So sánh tài liệu', icon: GitCompare, color: 'av-4' },
  { href: '/tasks', label: 'Công việc', icon: SquareKanban, color: 'av-2' },
];

export function QuickActions() {
  const [isUploading, setUploading] = useState(false);
  return (
    <>
      <div className="quick">
        <button type="button" onClick={() => setUploading(true)}><span className="icon-tile av-0"><Upload size={18} /></span>Tải tài liệu lên</button>
        {LINKS.map(({ href, label, icon: Icon, color }) => (
          <Link key={href} href={href}><span className={`icon-tile ${color}`}><Icon size={18} /></span>{label}</Link>
        ))}
      </div>
      {/* outside .quick: its child styles would otherwise repaint the modal overlay */}
      {isUploading && <UploadModal onClose={() => setUploading(false)} />}
    </>
  );
}
