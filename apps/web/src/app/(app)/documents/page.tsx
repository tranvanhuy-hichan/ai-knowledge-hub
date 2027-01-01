'use client';

import { Plus } from 'lucide-react';
import { useState } from 'react';
import { DocumentList } from '@/features/documents/DocumentList';
import { UploadModal } from '@/features/documents/UploadModal';

export default function DocumentsPage() {
  const [isUploading, setUploading] = useState(false);
  return (
    <>
      <DocumentList
        title="Tài liệu"
        action={<button type="button" className="btn primary" onClick={() => setUploading(true)}><Plus size={16} />Tải lên</button>}
      />
      {isUploading && <UploadModal onClose={() => setUploading(false)} />}
    </>
  );
}
