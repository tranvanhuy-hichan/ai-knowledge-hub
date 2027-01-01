'use client';

import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { FormModal } from '@/components/FormModal';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { KnowledgeBase, Page } from '@/lib/types';
import { FileDrop } from './FileDrop';

export function UploadModal({ kbId, onClose }: { kbId?: string; onClose: () => void }) {
  const org = useOrg();
  const [files, setFiles] = useState<File[]>([]);
  const [progress, setProgress] = useState('');
  const config = useQuery({ queryKey: ['config'], queryFn: () => apiGet<{ maxUploadMb: number }>('/config') });
  const bases = useQuery({
    queryKey: ['knowledge-bases', org.id, 'all'],
    queryFn: () => apiGet<Page<KnowledgeBase>>(`/orgs/${org.id}/knowledge-bases?pageSize=100`),
    enabled: kbId === undefined,
  });

  // one request per file, so one bad file says which one it was
  async function upload(form: FormData): Promise<void> {
    const target = kbId ?? String(form.get('kbId') ?? '');
    if (target === '') {
      throw new Error('Hãy tạo hoặc chọn một kho trước');
    }
    if (files.length === 0) {
      throw new Error('Hãy chọn ít nhất một tệp');
    }
    const failures: string[] = [];
    const failed: File[] = [];
    for (const [index, file] of files.entries()) {
      setProgress(`Đang tải ${index + 1}/${files.length}: ${file.name}`);
      const body = new FormData();
      body.set('file', file);
      try {
        await apiSend('POST', `/knowledge-bases/${target}/documents`, body);
      } catch (error) {
        failures.push(`${file.name}: ${(error as Error).message}`);
        failed.push(file);
      }
    }
    setProgress('');
    if (failures.length > 0) {
      // keep only what did not go through, so sending again does not add the others twice
      setFiles(failed);
      const more = failures.length > 3 ? `. Còn ${failures.length - 3} tệp khác chưa tải được.` : '';
      throw new Error(failures.slice(0, 3).join('. ') + more);
    }
  }

  return (
    <FormModal title="Tải tài liệu lên" submitLabel={files.length > 1 ? `Thêm ${files.length} tài liệu` : 'Thêm tài liệu'} onSubmit={upload} onClose={onClose}>
      {kbId === undefined && (
        <div className="field">
          <label htmlFor="kbId">Chọn kho</label>
          <select className="select" id="kbId" name="kbId">
            {bases.data?.items.map((kb) => <option key={kb.id} value={kb.id}>{kb.name}</option>)}
          </select>
        </div>
      )}
      <FileDrop files={files} onChange={setFiles} maxMb={config.data?.maxUploadMb} />
      {progress !== '' && <span className="muted" role="status">{progress}</span>}
    </FormModal>
  );
}
