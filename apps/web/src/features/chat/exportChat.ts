import { apiGet } from '@/lib/api';
import type { Message, Page } from '@/lib/types';

/** Saves the whole conversation as a Markdown file. */
export async function exportChat(conversationId: string, title: string): Promise<void> {
  const messages: Message[] = [];
  let page = 1;
  let total = 0;
  do {
    const result = await apiGet<Page<Message>>(`/conversations/${conversationId}/messages?page=${page}&pageSize=100`);
    // page 1 holds the newest messages, so every further page goes in front
    messages.unshift(...result.items);
    total = result.total;
    page += 1;
  } while (messages.length < total);

  const blocks = messages.map((message) => {
    const author = message.role === 'user' ? 'Hỏi' : 'Trả lời';
    const sources = message.citations.map((item) => `- [${item.marker}] ${item.documentName}, trang ${item.pageNumber}`);
    return [`## ${author}`, message.content, ...sources].join('\n\n');
  });
  const file = new Blob([`# ${title}\n\n${blocks.join('\n\n')}\n`], { type: 'text/markdown' });
  const url = URL.createObjectURL(file);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${title.replace(/[\\/:*?"<>|]/g, ' ').trim()}.md`;
  link.click();
  URL.revokeObjectURL(url);
}
