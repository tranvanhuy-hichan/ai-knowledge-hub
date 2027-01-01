'use client';

import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { FormModal } from '@/components/FormModal';
import { Empty, Loaded } from '@/components/ui';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { KB_ROLE_LABELS } from '@/lib/format';
import type { Grant, Member } from '@/lib/types';

export function PermissionsModal({ member, onClose }: { member: Member; onClose: () => void }) {
  const org = useOrg();
  const path = `/orgs/${org.id}/members/${member.userId}/knowledge-bases`;
  const query = useQuery({ queryKey: ['grants', member.userId], queryFn: () => apiGet<Grant[]>(path) });
  const [changed, setChanged] = useState<Record<string, string>>({});

  function save() {
    const grants = Object.entries(changed).map(([kbId, role]) => ({ kbId, role }));
    return apiSend('PUT', path, { grants });
  }

  return (
    <FormModal title={`Quyền kho: ${member.fullName}`} onSubmit={save} onClose={onClose}>
      <Loaded query={query}>
        {(grants) => (
          <div className="grant-list">
            {grants.length === 0 && <Empty text="Chưa có kho tri thức nào" />}
            {grants.map((grant) => (
              <label key={grant.kbId} className="grant">
                <span className="grow">
                  <b>{grant.name}</b>
                  <small>{grant.visibility === 'organization' ? 'Kho chung, ai cũng xem được' : 'Kho riêng tư'}</small>
                </span>
                <select className="select" value={changed[grant.kbId] ?? grant.role} onChange={(e) => setChanged({ ...changed, [grant.kbId]: e.target.value })}>
                  <option value="">{grant.visibility === 'organization' ? 'Chỉ xem' : 'Không được dùng'}</option>
                  {Object.entries(KB_ROLE_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                </select>
              </label>
            ))}
          </div>
        )}
      </Loaded>
    </FormModal>
  );
}
