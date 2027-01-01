'use client';

import { useMutation } from '@tanstack/react-query';
import { Eye, EyeOff, LockKeyhole, Mail } from 'lucide-react';
import { Brand } from '@/components/Brand';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { GoogleButton } from '@/features/orgs/GoogleButton';
import { apiSend, setToken } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [showPassword, setShowPassword] = useState(false);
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
    <main className="login-screen">
      <section className="panel signin">
        <Brand />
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
            <div className="login-input">
              <Mail size={18} aria-hidden="true" />
              <input className="input" id="email" type="email" autoComplete="username" placeholder="ten@congty.vn" required value={email} disabled={hasCode} onChange={(e) => setEmail(e.target.value)} />
            </div>
          </div>
          {!usesCode && (
            <div className="field">
              <label htmlFor="password">Mật khẩu</label>
              <div className="login-input">
                <LockKeyhole size={18} aria-hidden="true" />
                <input className="input" id="password" name="password" type={showPassword ? 'text' : 'password'} placeholder="Nhập mật khẩu" required autoComplete="current-password" />
                <button type="button" aria-label={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'} onClick={() => setShowPassword(!showPassword)}>
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>
          )}
          {usesCode && hasCode && (
            <>
              <div className="field">
                <label htmlFor="code">Mã đăng nhập</label>
                <input className="input" id="code" name="code" required autoComplete="one-time-code" inputMode="numeric" autoFocus />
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
          <button type="button" className="btn ghost" onClick={() => { setShowPassword(false); setUsesCode(!usesCode); setHasCode(false); }}>
            {usesCode ? 'Dùng mật khẩu' : 'Dùng mã gửi qua email'}
          </button>
        </form>
        <GoogleButton onToken={signIn} />
      </section>
    </main>
  );
}
