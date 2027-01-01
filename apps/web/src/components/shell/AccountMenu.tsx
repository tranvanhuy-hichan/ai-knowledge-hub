'use client';

import { ChevronDown, KeyRound, LogOut } from 'lucide-react';
import { useEffect, useState } from 'react';
import { ThemeChoice } from '@/features/theme/ThemeChoice';
import { PasswordModal } from '@/features/accounts/PasswordModal';
import { useSession } from '@/lib/auth';
import { avatarClass, initials, ORG_ROLE_LABELS } from '@/lib/format';

export function AccountMenu() {
  const { user, org, signOut } = useSession();
  const [isOpen, setOpen] = useState(false);
  const [isChangingPassword, setChangingPassword] = useState(false);
  const avatar = `avatar sm ${avatarClass(user.fullName)}`;

  useEffect(() => {
    function closeOnEscape(event: KeyboardEvent): void {
      if (event.key === 'Escape') {
        setOpen(false);
      }
    }
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, []);

  return (
    <div className="menu-wrap">
      <button type="button" className="account" aria-label={`Tài khoản ${user.fullName}`} aria-expanded={isOpen} onClick={() => setOpen(!isOpen)}>
        <span className={avatar}>{initials(user.fullName)}</span>
        <span className="account-name truncate">{user.fullName}</span>
        <ChevronDown size={15} />
      </button>
      {isOpen && (
        <>
          <div className="menu-shade" onClick={() => setOpen(false)} />
          <div className="menu right account-menu">
            <div className="account-info">
              <span className={avatar}>{initials(user.fullName)}</span>
              <div className="grow">
                <b className="truncate">{user.fullName}</b>
                <small className="truncate" title={user.email}>{user.email}</small>
                <span className="tag accent">{ORG_ROLE_LABELS[org?.role ?? 'member']}</span>
              </div>
            </div>
            <ThemeChoice />
            <button type="button" className="menu-item" onClick={() => { setOpen(false); setChangingPassword(true); }}><KeyRound size={17} />Đổi mật khẩu</button>
            <button type="button" className="menu-item danger" onClick={signOut}><LogOut size={17} />Đăng xuất</button>
          </div>
        </>
      )}
      {isChangingPassword && <PasswordModal onClose={() => setChangingPassword(false)} />}
    </div>
  );
}
