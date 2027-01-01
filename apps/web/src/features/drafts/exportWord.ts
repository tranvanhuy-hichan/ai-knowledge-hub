import { request } from '@/lib/api';

export async function toWord(content: string): Promise<Blob> {
  const response = await request('/drafts/word', { method: 'POST', body: JSON.stringify({ content }) });
  return response.blob();
}

export function fileName(title: string): string {
  const safe = title.replace(/[\\/:*?"<>|]+/g, ' ').trim();
  return `${safe || 'van-ban'}.docx`;
}

export async function downloadWord(title: string, content: string): Promise<void> {
  const url = URL.createObjectURL(await toWord(content));
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName(title);
  link.click();
  URL.revokeObjectURL(url);
}
