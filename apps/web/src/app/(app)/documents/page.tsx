'use client';

import { Plus } from 'lucide-react';
import { useState } from 'react';
import { DocumentList } from '@/features/documents/DocumentList';
import { UploadModal } from '@/features/documents/UploadModal';
import { ReadingList } from '@/features/reading/ReadingList';
import { useUnreadCount } from '@/features/reading/useUnreadCount';
import { useListParams } from '@/lib/useListParams';

export default function DocumentsPage() {
  const params = useListParams();
  const unread = useUnreadCount();
  const [isUploading, setUploading] = useState(false);
  const tab = params.get('tab');
  const tabs = [
    { value: '', label: 'Tài liệu' },
    { value: 'mine', label: unread > 0 ? `Cần đọc (${unread})` : 'Cần đọc' },
    { value: 'sent', label: 'Đã yêu cầu' },
  ];
  const switcher = (
    <div className="page-tabs">
      {tabs.map((item) => (
        <button key={item.value} type="button" className={tab === item.value ? 'active' : undefined} onClick={() => params.setFilter('tab', item.value)}>{item.label}</button>
      ))}
    </div>
  );

  if (tab === 'mine' || tab === 'sent') {
    return (
      <>
        <div className="toolbar"><h1>Tài liệu</h1>{switcher}</div>
        <ReadingList scope={tab} />
      </>
    );
  }
  return (
    <>
      <DocumentList
        title="Tài liệu"
        tabs={switcher}
        action={<button type="button" className="btn primary" onClick={() => setUploading(true)}><Plus size={16} />Tải lên</button>}
      />
      {isUploading && <UploadModal onClose={() => setUploading(false)} />}
    </>
  );
}
