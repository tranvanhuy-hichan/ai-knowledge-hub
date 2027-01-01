'use client';

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { BookCheck, Download, Library, Pencil, RefreshCw, ScrollText, Sparkles, Trash2 } from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { MoreMenu } from '@/components/MoreMenu';
import { ConfirmButton } from '@/components/ui';
import { ReadStatus } from '@/features/reading/ReadStatus';
import { useReadState } from '@/features/reading/useReadState';
import { apiSend, downloadFile } from '@/lib/api';
import { canEdit, formatDate, formatSize, STATUS_LABELS } from '@/lib/format';
import type { DocumentItem } from '@/lib/types';
import { EditDocumentModal } from './EditDocumentModal';

/** The name with its facts, what is used often, and the rest behind the three dots. */
export function DocumentHeader({ document, onSummarize, isSummarizing }: {
  document: DocumentItem; onSummarize: () => void; isSummarizing: boolean;
}) {
  const { id } = document;
  const router = useRouter();
  const queryClient = useQueryClient();
  const [isEditing, setEditing] = useState(false);
  const [isAsking, setAsking] = useState(false);
  const read = useReadState(id).data;
  const canAsk = read !== undefined && read.canManage && !read.isRequested && read.candidates.length > 0;
  const isReady = document.status === 'ready';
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
  const failure = reprocess.error ?? remove.error;

  return (
    <>
      <div className="doc-head">
        <div className="doc-heading">
          <h1 title={document.name}>{document.name}</h1>
          <p className="doc-facts">
            <span className={`status ${document.status}`}>{STATUS_LABELS[document.status]}</span>
            <Link href={`/knowledge-bases/${document.kbId}`}><Library size={14} />{document.kbName}</Link>
            <span>{formatSize(document.sizeBytes)}</span>
            {document.pageCount > 0 && <span>{document.pageCount} trang</span>}
            <span>Tải lên {formatDate(document.createdAt)}</span>
          </p>
        </div>
        <div className="doc-actions">
          <ReadStatus documentId={id} isAsking={isAsking} onAsking={setAsking} />
          {isReady && (
            <>
              <button type="button" title={isSummarizing ? 'Đang tóm tắt' : 'Tóm tắt'} className="btn sm" disabled={isSummarizing} onClick={onSummarize}><ScrollText size={15} /><span className="action-label">{isSummarizing ? 'Đang tóm tắt' : 'Tóm tắt'}</span></button>
              <Link title="Hỏi AI" className="btn sm" href={`/chat?doc=${id}`}><Sparkles size={15} /><span className="action-label">Hỏi AI</span></Link>
            </>
          )}
          {canAsk && <button type="button" title="Yêu cầu đọc" className="btn sm" onClick={() => setAsking(true)}><BookCheck size={15} /><span className="action-detail">Yêu cầu đọc</span></button>}
          {canEdit(document.myRole) && <button type="button" title="Sửa" className="btn sm" onClick={() => setEditing(true)}><Pencil size={15} /><span className="action-detail">Sửa</span></button>}
          <button type="button" title="Tải xuống" className="btn sm primary" onClick={() => downloadFile(`/documents/${id}/file`, document.name)}><Download size={15} /><span className="action-detail">Tải xuống</span></button>
          {canEdit(document.myRole) && (
            <MoreMenu>
              <button type="button" className="menu-item" disabled={reprocess.isPending} onClick={() => reprocess.mutate()}><RefreshCw size={17} />Xử lý lại</button>
              <ConfirmButton label="Xóa" message="Xóa tài liệu này?" icon={<Trash2 size={17} />} className="menu-item danger" onConfirm={() => remove.mutate()} />
            </MoreMenu>
          )}
        </div>
      </div>
      {document.errorMessage && <p className="error">{document.errorMessage}</p>}
      {failure && <p className="error">{failure.message}</p>}
      {isEditing && <EditDocumentModal document={document} onClose={() => setEditing(false)} />}
    </>
  );
}
