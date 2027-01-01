'use client';

import { FormModal } from '@/components/FormModal';
import { apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';

export function AccountModal({ onClose }: { onClose: () => void }) {
  const org = useOrg();
  return (
    <FormModal title="Tạo tài khoản" submitLabel="Tạo" onClose={onClose} onSubmit={(form) => apiSend('POST', `/orgs/${org.id}/accounts`, Object.fromEntries(form))}>
      <div className="field">
        <label htmlFor="fullName">Họ tên</label>
        <input className="input" id="fullName" name="fullName" required maxLength={120} autoComplete="off" />
      </div>
      <div className="field">
        <label htmlFor="email">Email đăng nhập</label>
        <input className="input" id="email" name="email" type="email" required autoComplete="off" />
      </div>
      <div className="field">
        <label htmlFor="password">Mật khẩu ban đầu (ít nhất 8 ký tự)</label>
        <input className="input" id="password" name="password" type="password" required minLength={8} maxLength={128} autoComplete="new-password" />
      </div>
      <div className="field">
        <label htmlFor="role">Vai trò</label>
        <select className="select" id="role" name="role" defaultValue="member">
          <option value="member">Thành viên</option>
          <option value="admin">Quản trị viên (toàn quyền)</option>
        </select>
      </div>
    </FormModal>
  );
}
