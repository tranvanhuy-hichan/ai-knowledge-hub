'use client';

import { useState } from 'react';
import { postStream } from '@/lib/stream';

export interface Source { documentId: string; documentName: string }

/** One streamed piece of text from the assistant, waiting for the author to accept it. */
export function useAiText() {
  const [text, setText] = useState('');
  const [sources, setSources] = useState<Source[]>([]);
  const [isWriting, setWriting] = useState(false);
  const [error, setError] = useState('');

  function reset(): void {
    setText('');
    setSources([]);
    setError('');
  }

  async function run(path: string, body: unknown): Promise<void> {
    reset();
    setWriting(true);
    let written = '';
    try {
      await postStream(path, body, (event) => {
        if (event.name === 'sources') {
          setSources(event.data);
        }
        if (event.name === 'token') {
          written += event.data.text;
          setText(written);
        }
        if (event.name === 'error') {
          setError(event.data.detail);
        }
      });
    } catch (failure) {
      setError((failure as Error).message);
    }
    setWriting(false);
  }

  return { text, sources, isWriting, error, run, reset };
}
