'use client';

import { useQuery } from '@tanstack/react-query';
import Script from 'next/script';
import { useRef, useState } from 'react';
import { apiGet, apiSend } from '@/lib/api';

// Shown only when the server has a Google client id.
export function GoogleButton({ onToken }: { onToken: (token: string) => void }) {
  const target = useRef<HTMLDivElement>(null);
  const [error, setError] = useState('');
  const config = useQuery({ queryKey: ['config'], queryFn: () => apiGet<{ googleClientId: string }>('/config') });
  const clientId = config.data?.googleClientId;

  async function signIn(credential: string): Promise<void> {
    try {
      const session = await apiSend<{ token: string }>('POST', '/auth/google', { credential });
      onToken(session.token);
    } catch (failure) {
      setError((failure as Error).message);
    }
  }

  function render(): void {
    const google = (window as any).google;
    google.accounts.id.initialize({ client_id: clientId, callback: (result: { credential: string }) => signIn(result.credential) });
    google.accounts.id.renderButton(target.current, { theme: 'outline', width: 320 });
  }

  if (!clientId) {
    return null;
  }
  return (
    <>
      <Script src="https://accounts.google.com/gsi/client" onReady={render} />
      <div ref={target} />
      {error && <p className="error">{error}</p>}
    </>
  );
}
