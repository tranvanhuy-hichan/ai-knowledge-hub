'use client';

import { useQuery } from '@tanstack/react-query';
import { FormModal } from '@/components/FormModal';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { canEdit } from '@/lib/format';
import type { DocumentItem, KnowledgeBase, Page } from '@/lib/types';

export function EditDocumentModal({ document, onClose }: { document: DocumentItem; onClose: () => void }) {
  const org = useOrg();
  const bases = useQuery({
    queryKey: ['knowledge-bases', org.id, 'all'],
    queryFn: () => apiGet<Page<KnowledgeBase>>(`/orgs/${org.id}/knowledge-bases?pageSize=100`),
  });
  // the list does not say my role; the server refuses a target I cannot edit
  const targets = bases.data?.items.filter((kb) => kb.myRole === '' || canEdit(kb.myRole)) ?? [];

  return (
    <FormModal
      title="Sửa tài liệu"
      onClose={onClose}
      onSubmit={(form) => apiSend('PATCH', `/documents/${document.id}`, { name: form.get('name'), kbId: form.get('kbId') })}
    >
      <div className="field">
        <label htmlFor="name">Tên</label>
        <input className="input" id="name" name="name" required defaultValue={document.name} />
      </div>
      <label htmlFor="kbId">Kho</label>
      {bases.data && (
        <select className="select" id="kbId" name="kbId" defaultValue={document.kbId}>
          {targets.map((kb) => <option key={kb.id} value={kb.id}>{kb.name}</option>)}
        </select>
      )}
    </FormModal>
  );
}
