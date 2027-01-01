'use client';

import { ChoicePills } from '@/components/ChoicePills';
import { FormModal } from '@/components/FormModal';
import { apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { KnowledgeBase } from '@/lib/types';
import { ColorPicker } from './ColorPicker';

export function KbModal({ kb, onClose }: { kb?: KnowledgeBase; onClose: () => void }) {
  const org = useOrg();

  function save(form: FormData) {
    const body = Object.fromEntries(form);
    if (kb) {
      return apiSend('PATCH', `/knowledge-bases/${kb.id}`, body);
    }
    return apiSend('POST', `/orgs/${org.id}/knowledge-bases`, body);
  }

  return (
    <FormModal title={kb ? 'Sửa kho' : 'Tạo kho'} onSubmit={save} onClose={onClose}>
      <div className="field">
        <label htmlFor="name">Tên kho</label>
        <input className="input" id="name" name="name" required maxLength={120} defaultValue={kb?.name} />
      </div>
      <div className="field">
        <label htmlFor="description">Mô tả</label>
        <textarea className="textarea" rows={3} id="description" name="description" maxLength={500} defaultValue={kb?.description} />
      </div>
      <div className="field">
        <label>Ai xem được</label>
        <ChoicePills label="Ai xem được" name="visibility" initial={kb?.visibility ?? 'private'} choices={[{ value: 'private', label: 'Người được chia sẻ' }, { value: 'organization', label: 'Mọi thành viên' }]} />
      </div>
      <div className="field">
        <label>Màu</label>
        <ColorPicker name="color" initial={kb?.color ?? 'green'} />
      </div>
    </FormModal>
  );
}
