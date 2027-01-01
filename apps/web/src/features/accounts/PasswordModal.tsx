'use client';

import { FormModal } from '@/components/FormModal';
import { apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { Member } from '@/lib/types';

/** Without a member: the signed-in person changes their own password. */
export function PasswordModal({ member, onClose }: { member?: Member; onClose: () => void }) {
  const org = useOrg();

  function save(form: FormData) {
    if (member) {
      return apiSend('PUT', `/orgs/${org.id}/members/${member.userId}/password`, { password: form.get('new') });
    }
    return apiSend('PUT', '/me/password', Object.fromEntries(form));
  }

  return (
    <FormModal title={member ? `Đặt lại mật khẩu: ${member.fullName}` : 'Đổi mật khẩu'} onSubmit={save} onClose={onClose}>
      {!member && (
        <div className="field">
          <label htmlFor="current">Mật khẩu hiện tại (bỏ trống nếu chưa đặt)</label>
          <input className="input" id="current" name="current" type="password" autoComplete="current-password" />
        </div>
      )}
      <div className="field">
        <label htmlFor="new">Mật khẩu mới (ít nhất 8 ký tự)</label>
        <input className="input" id="new" name="new" type="password" required minLength={8} maxLength={128} autoComplete="new-password" />
      </div>
    </FormModal>
  );
}
