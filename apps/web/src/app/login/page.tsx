'use client';

import { useMutation } from '@tanstack/react-query';
import { Layers } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { GoogleButton } from '@/features/orgs/GoogleButton';
import { apiSend, setToken } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [hasCode, setHasCode] = useState(false);
  const [usesCode, setUsesCode] = useState(false);

  const withPassword = useMutation({
    mutationFn: (form: FormData) => apiSend<{ token: string }>('POST', '/auth/password', { email, password: form.get('password') }),
    onSuccess: (session) => signIn(session.token),
  });

  const requestCode = useMutation({
    mutationFn: () => apiSend<{ devCode: string | null }>('POST', '/auth/email-code', { email }),
    onSuccess: () => setHasCode(true),
  });
  const verify = useMutation({
    mutationFn: (form: FormData) => apiSend<{ token: string }>('POST', '/auth/email-code/verify', {
      email, code: form.get('code'), fullName: form.get('fullName'),
    }),
    onSuccess: (session) => signIn(session.token),
  });

  function signIn(token: string): void {
    setToken(token);
    router.replace('/');
  }

  const error = usesCode ? requestCode.error ?? verify.error : withPassword.error;
  return (
    <div className="panel signin">
      <div className="brand"><span className="brand-mark"><Layers size={20} /></span>KnowledgeHub</div>
      <h1>Đăng nhập</h1>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (!usesCode) {
            withPassword.mutate(new FormData(event.currentTarget));
            return;
          }
          if (hasCode) {
            verify.mutate(new FormData(event.currentTarget));
            return;
          }
          requestCode.mutate();
        }}
      >
        <div className="field">
          <label htmlFor="email">Email</label>
          <input className="input" id="email" type="email" required value={email} disabled={hasCode} onChange={(e) => setEmail(e.target.value)} />
        </div>
        {!usesCode && (
          <div className="field">
            <label htmlFor="password">Mật khẩu</label>
            <input className="input" id="password" name="password" type="password" required autoComplete="current-password" />
          </div>
        )}
        {usesCode && hasCode && (
          <>
            <div className="field">
              <label htmlFor="code">Mã đăng nhập</label>
              <input className="input" id="code" name="code" required inputMode="numeric" autoFocus />
            </div>
            <div className="field">
              <label htmlFor="fullName">Họ tên (lần đầu)</label>
              <input className="input" id="fullName" name="fullName" />
            </div>
          </>
        )}
        {usesCode && hasCode && requestCode.data && !requestCode.data.devCode && <p className="muted">Tài khoản đã đặt mật khẩu thì mã không hiện ở đây, hãy đăng nhập bằng mật khẩu.</p>}
        {usesCode && requestCode.data?.devCode && <p className="muted">Mã thử nghiệm: <b>{requestCode.data.devCode}</b></p>}
        {error && <p className="error">{error.message}</p>}
        <button type="submit" className="btn primary" disabled={requestCode.isPending || verify.isPending || withPassword.isPending}>
          {!usesCode || hasCode ? 'Đăng nhập' : 'Gửi mã'}
        </button>
        {usesCode && hasCode && <button type="button" className="btn ghost" onClick={() => setHasCode(false)}>Đổi email</button>}
        <button type="button" className="btn ghost" onClick={() => { setUsesCode(!usesCode); setHasCode(false); }}>
          {usesCode ? 'Đăng nhập bằng mật khẩu' : 'Đăng nhập bằng mã gửi qua email'}
        </button>
      </form>
      <GoogleButton onToken={signIn} />
    </div>
  );
}
