'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { X } from 'lucide-react';
import { Loaded, Modal } from '@/components/ui';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { KB_ROLE_LABELS } from '@/lib/format';
import type { Member, Page } from '@/lib/types';

export function ShareModal({ kbId, onClose }: { kbId: string; onClose: () => void }) {
  const org = useOrg();
  const queryClient = useQueryClient();
  const shared = useQuery({ queryKey: ['kb-members', kbId], queryFn: () => apiGet<Member[]>(`/knowledge-bases/${kbId}/members`) });
  const members = useQuery({ queryKey: ['members', org.id, 'all'], queryFn: () => apiGet<Page<Member>>(`/orgs/${org.id}/members?pageSize=100`) });
  const change = useMutation({
    mutationFn: ({ userId, role }: { userId: string; role: string }) => {
      const path = `/knowledge-bases/${kbId}/members/${userId}`;
      if (role === '') {
        return apiSend('DELETE', path);
      }
      return apiSend('PUT', path, { role });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['kb-members', kbId] }),
  });
  const sharedIds = new Set(shared.data?.map((item) => item.userId));
  const others = members.data?.items.filter((item) => !sharedIds.has(item.userId)) ?? [];

  return (
    <Modal title="Chia sẻ kho" onClose={onClose}>
      <div className="field">
      <label htmlFor="add">Thêm người</label>
      <select className="select" style={{ width: '100%' }} id="add" value="" onChange={(e) => change.mutate({ userId: e.target.value, role: 'viewer' })}>
        <option value="">Chọn thành viên</option>
        {others.map((item) => <option key={item.userId} value={item.userId}>{item.fullName} ({item.email})</option>)}
      </select>
      </div>
      {change.isError && <p className="error">{change.error.message}</p>}
      <Loaded query={shared}>
        {(people) => people.map((person) => (
          <div className="share-row" key={person.userId}>
            <div className="grow"><b>{person.fullName}</b><div className="muted small truncate">{person.email}</div></div>
            <select className="select" aria-label="Vai trò" value={person.role} onChange={(e) => change.mutate({ userId: person.userId, role: e.target.value })}>
              {Object.entries(KB_ROLE_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
            <button type="button" className="btn sm ghost danger icon-only" aria-label="Gỡ" title="Gỡ" onClick={() => change.mutate({ userId: person.userId, role: '' })}><X size={16} /></button>
          </div>
        ))}
      </Loaded>
    </Modal>
  );
}
