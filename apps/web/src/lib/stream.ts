import { request } from './api';

export type StreamEvent = { name: string; data: any };

function parseBlock(block: string): StreamEvent | null {
  const [first, second] = block.split('\n');
  if (!first?.startsWith('event: ') || !second?.startsWith('data: ')) {
    return null;
  }
  return { name: first.slice(7), data: JSON.parse(second.slice(6)) };
}

// EventSource cannot send the Authorization header, so the stream is read by hand.
export async function postStream(path: string, body: unknown, onEvent: (event: StreamEvent) => void): Promise<void> {
  const response = await request(path, { method: 'POST', body: JSON.stringify(body) });
  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  while (true) {
    const { done, value } = await reader.read();
    if (done) {
      return;
    }
    buffer += decoder.decode(value, { stream: true });
    const blocks = buffer.split('\n\n');
    buffer = blocks.pop() ?? '';
    for (const block of blocks) {
      const event = parseBlock(block);
      if (event !== null) {
        onEvent(event);
      }
    }
  }
}
