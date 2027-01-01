'use client';

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useEffect, useRef } from 'react';
import { Brand } from '@/components/Brand';
import { apiSend } from '@/lib/api';
import { useSession } from '@/lib/auth';

/** Shown to somebody who is signed in but not a member: the very first person sets the system up. */
export function SetUp() {
  const queryClient = useQueryClient();
  const { signOut } = useSession();
  const setUp = useMutation({
    mutationFn: () => apiSend('POST', '/orgs'),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['me'] }),
  });
  const started = useRef(false);
  const { mutate } = setUp;

  useEffect(() => {
    if (!started.current) {
      started.current = true;
      mutate();
    }
  }, [mutate]);

  return (
    <div className="panel signin">
      <h1><Brand /></h1>
      {setUp.isError ? <p className="error">{setUp.error.message}</p> : <p className="muted">Đang chuẩn bị...</p>}
      <button type="button" className="btn" onClick={signOut}>Đăng xuất</button>
    </div>
  );
}
