'use client';

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { BookCheck, CheckCheck } from 'lucide-react';
import { useState } from 'react';
import { apiSend } from '@/lib/api';
import { formatDate } from '@/lib/format';
import { AskToReadModal } from './AskToReadModal';
import { ReadersModal } from './ReadersModal';
import { useReadState } from './useReadState';

const dueText = (date: string | null) => (date === null ? '' : ` · hạn ${new Date(date).toLocaleDateString('vi-VN')}`);

/** Sits in a document's header: confirm, or follow who has read. Asking starts from the menu there. */
export function ReadStatus({ documentId, isAsking, onAsking }: {
  documentId: string; isAsking: boolean; onAsking: (isAsking: boolean) => void;
}) {
  const queryClient = useQueryClient();
  const [isListing, setListing] = useState(false);
  const query = useReadState(documentId);
  const confirm = useMutation({
    mutationFn: () => apiSend('POST', `/documents/${documentId}/reading/confirm`),
    onSuccess: () => queryClient.invalidateQueries(),
  });
  const state = query.data;
  if (state === undefined) {
    return null;
  }
  const mustConfirm = state.isMine && state.myReadAt === null;

  return (
    <>
      {mustConfirm && (
        <button type="button" className="btn sm primary" title={`Tôi đã đọc${dueText(state.dueDate)}`} disabled={confirm.isPending} onClick={() => confirm.mutate()}>
          <CheckCheck size={14} /><span className="action-detail">Tôi đã đọc{dueText(state.dueDate)}</span>
        </button>
      )}
      {state.isMine && !mustConfirm && <span className="status ready" title={`Bạn đã đọc ${formatDate(state.myReadAt ?? '')}`}><CheckCheck size={14} /><span className="action-detail">Bạn đã đọc {formatDate(state.myReadAt ?? '')}</span></span>}
      {state.canManage && state.isRequested && (
        <button type="button" className="btn sm soft" title={`${state.readCount}/${state.total} đã đọc`} onClick={() => setListing(true)}>
          <BookCheck size={14} /><span className="action-detail">{state.readCount}/{state.total} đã đọc</span>
        </button>
      )}
      {confirm.error && <span className="error">{confirm.error.message}</span>}
      {isListing && !isAsking && <ReadersModal documentId={documentId} state={state} onAdd={() => { setListing(false); onAsking(true); }} onClose={() => setListing(false)} />}
      {isAsking && <AskToReadModal documentId={documentId} candidates={state.candidates} dueDate={state.dueDate} onClose={() => onAsking(false)} />}
    </>
  );
}
