'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { useSystemTheme } from '@/features/theme/useSystemTheme';

export function Providers({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => new QueryClient({ defaultOptions: { queries: { retry: false } } }));
  useSystemTheme();
  useEffect(() => {
    if ('serviceWorker' in navigator && window.isSecureContext) {
      navigator.serviceWorker.register('/sw.js').catch((error) => console.warn('Service worker', error));
    }
  }, []);

  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}
