import type { Metadata, Viewport } from 'next';
import { Be_Vietnam_Pro, Bricolage_Grotesque } from 'next/font/google';
import '@/styles/tokens.css';
import '@/styles/base.css';
import '@/styles/components.css';
import '@/styles/shell.css';
import '@/styles/pages.css';
import '@/styles/editor.css';
import '@/styles/statistics.css';
import '@/styles/work.css';
import '@/styles/mobile.css';
import '@/styles/dark.css';
import { THEME_SCRIPT } from '@/features/theme/theme';
import { Providers } from './providers';

const bodyFont = Be_Vietnam_Pro({ subsets: ['latin', 'vietnamese'], weight: ['400', '500', '600', '700'], variable: '--font-body' });
const displayFont = Bricolage_Grotesque({ subsets: ['latin', 'vietnamese'], weight: ['700'], variable: '--font-display' });

export const metadata: Metadata = {
  title: 'Knowledge Hub',
  manifest: '/manifest.webmanifest',
  icons: { icon: '/icon.svg', apple: '/kh-180.png' },
  appleWebApp: { capable: true, title: 'Knowledge Hub' },
};
export const viewport: Viewport = { width: 'device-width', initialScale: 1, maximumScale: 1, userScalable: false, themeColor: '#5f42e7' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" className={`${bodyFont.variable} ${displayFont.variable}`} suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} /></head>
      <body><Providers>{children}</Providers></body>
    </html>
  );
}
