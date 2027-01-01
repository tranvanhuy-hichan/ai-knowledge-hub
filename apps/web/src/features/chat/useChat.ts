'use client';

import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';
import { apiGet, apiSend, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { Conversation, DocumentItem, KnowledgeBase, Message, Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';
import { useAsk } from './useAsk';

const TITLE_LENGTH = 60;

export function useChat() {
  const org = useOrg();
  const router = useRouter();
  const queryClient = useQueryClient();
  const params = useListParams();
  const activeId = params.get('c');
  const documentId = params.get('doc'); // set when the questions are about one document
  const [page, setPage] = useState(1); // page 1 holds the newest messages
  const [draftScope, setDraftScope] = useState<string[]>([]);
  const { ask, pending, error } = useAsk();
  const [failure, setFailure] = useState('');

  const history = useQuery({
    queryKey: ['conversations', org.id, params.page],
    queryFn: () => apiGet<Page<Conversation>>(`/orgs/${org.id}/conversations?page=${params.page}`),
  });
  const bases = useQuery({
    queryKey: ['knowledge-bases', org.id, 'all'],
    queryFn: () => apiGet<Page<KnowledgeBase>>(`/orgs/${org.id}/knowledge-bases?pageSize=100`),
  });
  const conversation = useQuery({
    queryKey: ['conversation', activeId],
    queryFn: () => apiGet<Conversation>(`/conversations/${activeId}`),
    enabled: activeId !== '',
  });
  const messages = useQuery({
    queryKey: ['messages', activeId, page],
    queryFn: () => apiGet<Page<Message>>(`/conversations/${activeId}/messages?page=${page}`),
    enabled: activeId !== '',
  });
  const chosen = useQuery({
    queryKey: ['document', documentId],
    queryFn: () => apiGet<DocumentItem>(`/documents/${documentId}`),
    enabled: documentId !== '',
  });
  const scope = activeId ? conversation.data?.kbIds ?? [] : draftScope;

  function address(id: string, doc: string): string {
    return `/chat${toQuery({ c: id, doc })}`;
  }

  function open(id: string): void {
    setPage(1);
    router.replace(address(id, ''));
  }

  async function send(question: string): Promise<void> {
    setFailure('');
    setPage(1);
    let id = activeId;
    try {
      if (id === '') {
        const title = question.slice(0, TITLE_LENGTH);
        const created = await apiSend<Conversation>('POST', `/orgs/${org.id}/conversations`, { title, kbIds: draftScope });
        id = created.id;
        router.replace(address(id, documentId));
      }
      await ask(id, question, documentId || undefined);
    } catch (problem) {
      setFailure((problem as Error).message);
    }
  }

  async function changeScope(kbIds: string[]): Promise<void> {
    if (activeId === '' || !conversation.data) {
      setDraftScope(kbIds);
      return;
    }
    await apiSend('PATCH', `/conversations/${activeId}`, { title: conversation.data.title, kbIds });
    await queryClient.invalidateQueries({ queryKey: ['conversation', activeId] });
  }

  async function remove(): Promise<void> {
    await apiSend('DELETE', `/conversations/${activeId}`);
    open('');
    await queryClient.invalidateQueries({ queryKey: ['conversations'] });
  }

  // a question typed on the home page arrives in the address and is sent once
  const asked = useRef(false);
  const initialQuestion = params.get('q');
  useEffect(() => {
    if (initialQuestion !== '' && !asked.current) {
      asked.current = true;
      send(initialQuestion);
    }
  });

  return {
    activeId, conversation, documentName: chosen.data?.name, clearDocument: () => router.replace(address(activeId, '')),
    history, bases, messages, scope, page, setPage, open, send, changeScope, remove,
    pending: pending?.conversationId === activeId ? pending : null,
    isBusy: pending !== null,
    error: failure || error,
    historyPage: params.setPage,
  };
}
