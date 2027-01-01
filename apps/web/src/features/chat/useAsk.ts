'use client';

import { useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { postStream } from '@/lib/stream';

export interface Pending { conversationId: string; question: string; answer: string }

export function useAsk() {
  const queryClient = useQueryClient();
  const [pending, setPending] = useState<Pending | null>(null);
  const [error, setError] = useState('');

  async function ask(conversationId: string, question: string, documentId?: string): Promise<void> {
    setError('');
    let answer = '';
    setPending({ conversationId, question, answer });
    try {
      await postStream(`/conversations/${conversationId}/messages`, { content: question, documentId }, (event) => {
        if (event.name === 'token') {
          answer += event.data.text;
          setPending({ conversationId, question, answer });
        }
        if (event.name === 'error') {
          setError(event.data.detail);
        }
      });
    } catch (failure) {
      setError((failure as Error).message);
    }
    await queryClient.invalidateQueries({ queryKey: ['messages', conversationId] });
    await queryClient.invalidateQueries({ queryKey: ['conversations'] });
    setPending(null);
  }

  return { ask, pending, error };
}
