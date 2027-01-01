'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useParams, useRouter } from 'next/navigation';
import { Pencil, Share2, Trash2, Upload } from 'lucide-react';
import { useState } from 'react';
import { ConfirmButton, Loaded } from '@/components/ui';
import { DocumentList } from '@/features/documents/DocumentList';
import { UploadModal } from '@/features/documents/UploadModal';
import { KbModal } from '@/features/knowledge-bases/KbModal';
import { ShareModal } from '@/features/knowledge-bases/ShareModal';
import { apiGet, apiSend } from '@/lib/api';
import { canEdit } from '@/lib/format';
import type { KnowledgeBase } from '@/lib/types';

export default function KnowledgeBasePage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const queryClient = useQueryClient();
  const [dialog, setDialog] = useState<'upload' | 'edit' | 'share' | null>(null);
  const query = useQuery({ queryKey: ['knowledge-base', id], queryFn: () => apiGet<KnowledgeBase>(`/knowledge-bases/${id}`) });
  const remove = useMutation({
    mutationFn: () => apiSend('DELETE', `/knowledge-bases/${id}`),
    onSuccess: () => {
      queryClient.removeQueries({ queryKey: ['knowledge-base', id] });
      router.replace('/knowledge-bases');
    },
  });
  const close = () => setDialog(null);

  return (
    <Loaded query={query}>
      {(kb) => (
        <>
          {remove.isError && <p className="error">{remove.error.message}</p>}
          <DocumentList
            kbId={id}
            title={kb.name}
            action={(
              <>
                {canEdit(kb.myRole) && <button type="button" className="btn primary" onClick={() => setDialog('upload')}><Upload size={16} />Tải lên</button>}
                {kb.myRole === 'manager' && (
                  <span className="toolbar-icons">
                    <button type="button" className="btn icon-only" aria-label="Chia sẻ" title="Chia sẻ" onClick={() => setDialog('share')}><Share2 size={16} /></button>
                    <button type="button" className="btn icon-only" aria-label="Sửa kho" title="Sửa kho" onClick={() => setDialog('edit')}><Pencil size={16} /></button>
                    <ConfirmButton label="Xóa kho" message="Xóa kho và mọi tài liệu trong kho?" icon={<Trash2 size={16} />} iconOnly className="btn danger icon-only" onConfirm={() => remove.mutate()} />
                  </span>
                )}
              </>
            )}
          />
          {dialog === 'upload' && <UploadModal kbId={id} onClose={close} />}
          {dialog === 'edit' && <KbModal kb={kb} onClose={close} />}
          {dialog === 'share' && <ShareModal kbId={id} onClose={close} />}
        </>
      )}
    </Loaded>
  );
}
