'use client';

import { useQuery } from '@tanstack/react-query';
import { FormModal } from '@/components/FormModal';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { KnowledgeBase, Page } from '@/lib/types';
import { fileName, toWord } from './exportWord';

export function SaveToKbModal({ title, content, onClose }: { title: string; content: string; onClose: () => void }) {
  const org = useOrg();
  const bases = useQuery({
    queryKey: ['knowledge-bases', org.id, 'all'],
    queryFn: () => apiGet<Page<KnowledgeBase>>(`/orgs/${org.id}/knowledge-bases?pageSize=100`),
  });

  async function save(form: FormData): Promise<void> {
    const target = String(form.get('kbId') ?? '');
    if (target === '') {
      throw new Error('Hãy tạo hoặc chọn một kho trước');
    }
    const body = new FormData();
    body.set('file', await toWord(content), fileName(title));
    await apiSend('POST', `/knowledge-bases/${target}/documents`, body);
  }

  return (
    <FormModal title="Lưu vào kho tài liệu" submitLabel="Lưu bản Word" onSubmit={save} onClose={onClose}>
      <div className="field">
        <label htmlFor="kbId">Chọn kho</label>
        <select className="select" id="kbId" name="kbId">
          {bases.data?.items.map((kb) => <option key={kb.id} value={kb.id}>{kb.name}</option>)}
        </select>
      </div>
    </FormModal>
  );
}
