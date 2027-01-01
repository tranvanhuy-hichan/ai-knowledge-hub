'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { KeyRound, Library, SquareKanban, UserPlus, X } from 'lucide-react';
import Link from 'next/link';
import { useState } from 'react';
import { AccountModal } from '@/features/accounts/AccountModal';
import { PasswordModal } from '@/features/accounts/PasswordModal';
import { PermissionsModal } from '@/features/accounts/PermissionsModal';
import { MoreMenu } from '@/components/MoreMenu';
import { ConfirmButton, Loaded, PageTitle, Pagination } from '@/components/ui';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg, useSession } from '@/lib/auth';
import { avatarClass, initials, ORG_ROLE_LABELS } from '@/lib/format';
import type { Member, Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

type Dialog = { kind: 'create' } | { kind: 'password' | 'permissions'; member: Member } | null;

export default function AccountsPage() {
  const org = useOrg();
  const { user } = useSession();
  const params = useListParams();
  const queryClient = useQueryClient();
  const [dialog, setDialog] = useState<Dialog>(null);
  const close = () => setDialog(null);
  const isAdmin = org.role !== 'member';
  const path = `/orgs/${org.id}/members?page=${params.page}`;
  const query = useQuery({ queryKey: ['members', path], queryFn: () => apiGet<Page<Member>>(path) });
  const change = useMutation({
    mutationFn: ({ userId, role }: { userId: string; role: string }) => {
      const target = `/orgs/${org.id}/members/${userId}`;
      if (role === '') {
        return apiSend('DELETE', target);
      }
      return apiSend('PATCH', target, { role });
    },
    onSuccess: () => queryClient.invalidateQueries(),
  });

  return (
    <>
      <PageTitle title="Tài khoản">
        {isAdmin && <button type="button" className="btn primary" onClick={() => setDialog({ kind: 'create' })}><UserPlus size={16} />Tạo tài khoản</button>}
      </PageTitle>
      {change.isError && <p className="error">{change.error.message}</p>}
      <Loaded query={query}>
        {(data) => (
          <>
            <div className="panel">
              <table className="table accounts">
                <thead><tr><th>Tài khoản</th><th>Vai trò</th>{isAdmin && <th>Phân quyền và công việc</th>}</tr></thead>
                <tbody>
                  {data.items.map((member) => {
                    const isSelf = member.userId === user.id;
                    const isFullAccess = member.role !== 'member';
                    const actions = (menu: boolean) => (
                      <>
                        {isFullAccess
                          ? <span className="tag">Toàn quyền mọi kho</span>
                          : <button type="button" className={menu ? 'menu-item' : 'btn sm soft'} onClick={() => setDialog({ kind: 'permissions', member })}><Library size={16} />Quyền kho</button>}
                        <Link className={menu ? 'menu-item' : 'btn sm'} href={`/tasks?assignee=${member.userId}`}><SquareKanban size={16} />Công việc</Link>
                        {!isSelf && (
                          <>
                            <button type="button" className={menu ? 'menu-item' : 'btn sm ghost icon-only'} aria-label="Đặt lại mật khẩu" title="Đặt lại mật khẩu" onClick={() => setDialog({ kind: 'password', member })}>
                              <KeyRound size={16} />{menu && 'Đặt lại mật khẩu'}
                            </button>
                            <ConfirmButton label="Gỡ tài khoản" message={`Gỡ ${member.email}? Người này sẽ không vào được nữa.`} icon={<X size={16} />} iconOnly={!menu} className={menu ? 'menu-item danger' : 'btn sm ghost danger icon-only'} onConfirm={() => change.mutate({ userId: member.userId, role: '' })} />
                          </>
                        )}
                      </>
                    );
                    return (
                      <tr key={member.userId}>
                        <td><div className="file"><span className={`avatar sm ${avatarClass(member.fullName)}`}>{initials(member.fullName)}</span><div><b>{member.fullName}</b><small>{member.email}</small></div></div></td>
                        <td>
                          {isAdmin && !isSelf ? (
                            <select className="select" aria-label="Vai trò" value={member.role} onChange={(e) => change.mutate({ userId: member.userId, role: e.target.value })}>
                              {Object.entries(ORG_ROLE_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                            </select>
                          ) : <span className="tag accent">{ORG_ROLE_LABELS[member.role]}</span>}
                        </td>
                        {isAdmin && (
                          <td>
                            <div className="account-actions">{actions(false)}</div>
                            <MoreMenu>{actions(true)}</MoreMenu>
                          </td>
                        )}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
          </>
        )}
      </Loaded>
      {dialog?.kind === 'create' && <AccountModal onClose={close} />}
      {dialog?.kind === 'password' && <PasswordModal member={dialog.member} onClose={close} />}
      {dialog?.kind === 'permissions' && <PermissionsModal member={dialog.member} onClose={close} />}
    </>
  );
}
