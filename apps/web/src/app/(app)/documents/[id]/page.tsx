'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { Download, Library, Pencil, RefreshCw, ScrollText, Sparkles, Trash2 } from 'lucide-react';
import { useState } from 'react';
import { ConfirmButton, Loaded, PageTitle } from '@/components/ui';
import { DocumentPreview } from '@/features/documents/DocumentPreview';
import { SummaryPanel, type Summary } from '@/features/documents/SummaryPanel';
import { EditDocumentModal } from '@/features/documents/EditDocumentModal';
import { apiGet, apiSend, downloadFile } from '@/lib/api';
import { canEdit, formatDate, formatSize, STATUS_LABELS } from '@/lib/format';
import type { DocumentItem } from '@/lib/types';

export default function DocumentPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const queryClient = useQueryClient();
  const [isEditing, setEditing] = useState(false);
  const query = useQuery({
    queryKey: ['document', id],
    queryFn: () => apiGet<DocumentItem>(`/documents/${id}`),
    refetchInterval: (state) => (['queued', 'processing'].includes(state.state.data?.status ?? '') ? 3000 : false),
  });
  const reprocess = useMutation({
    mutationFn: () => apiSend('POST', `/documents/${id}/reprocess`),
    onSuccess: () => queryClient.invalidateQueries(),
  });
  const remove = useMutation({
    mutationFn: () => apiSend('DELETE', `/documents/${id}`),
    onSuccess: () => {
      queryClient.removeQueries({ queryKey: ['document', id] });
      router.replace('/documents');
    },
  });
  const summarize = useMutation({ mutationFn: () => apiSend<Summary>('POST', `/documents/${id}/summary`) });
  const failure = reprocess.error ?? remove.error ?? summarize.error;

  return (
    <Loaded query={query}>
      {(document) => (
        <>
          <PageTitle title={document.name}>
            <Link className="btn" href={`/knowledge-bases/${document.kbId}`}><Library size={16} />{document.kbName}</Link>
            <button type="button" className="btn primary" onClick={() => downloadFile(`/documents/${id}/file`, document.name)}><Download size={16} />Tải xuống</button>
            {document.status === 'ready' && (
              <>
                <button type="button" className="btn" disabled={summarize.isPending} onClick={() => summarize.mutate()}><ScrollText size={16} />{summarize.isPending ? 'Đang tóm tắt' : 'Tóm tắt'}</button>
                <Link className="btn" href={`/chat?doc=${id}`}><Sparkles size={16} />Hỏi AI</Link>
              </>
            )}
            {canEdit(document.myRole) && (
              <>
                <button type="button" className="btn" onClick={() => setEditing(true)}><Pencil size={16} />Sửa</button>
                <button type="button" className="btn" disabled={reprocess.isPending} onClick={() => reprocess.mutate()}><RefreshCw size={16} />Xử lý lại</button>
                <ConfirmButton label="Xóa" message="Xóa tài liệu này?" icon={<Trash2 size={16} />} className="btn danger" onConfirm={() => remove.mutate()} />
              </>
            )}
          </PageTitle>
          {failure && <p className="error">{failure.message}</p>}
          <div className="doc-meta">
            <span className={`status ${document.status}`}>{STATUS_LABELS[document.status]}</span>
            <span>{formatSize(document.sizeBytes)}</span>
            {document.pageCount > 0 && <span>{document.pageCount} trang</span>}
            <span>Tải lên {formatDate(document.createdAt)}</span>
            {document.errorMessage && <span className="error">{document.errorMessage}</span>}
          </div>
          {summarize.data && <SummaryPanel result={summarize.data} onClose={summarize.reset} />}
          <DocumentPreview id={id} name={document.name} />
          {isEditing && <EditDocumentModal document={document} onClose={() => setEditing(false)} />}
        </>
      )}
    </Loaded>
  );
}
