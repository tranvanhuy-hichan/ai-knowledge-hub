import { AlertCircle, CloudCheck, LoaderCircle } from 'lucide-react';

import type { SaveState } from '@/features/drafts/useAutosave';

const SAVE_LABELS: Record<SaveState, string> = { saved: 'Đã lưu', pending: 'Đang lưu...', failed: 'Chưa lưu được' };
const SAVE_ICONS: Record<SaveState, typeof CloudCheck> = { saved: CloudCheck, pending: LoaderCircle, failed: AlertCircle };

export function SaveStatus({ state }: { state: SaveState }) {
  const Icon = SAVE_ICONS[state];
  return <span className={`save-status ${state}`} role="status"><Icon size={14} />{SAVE_LABELS[state]}</span>;
}
