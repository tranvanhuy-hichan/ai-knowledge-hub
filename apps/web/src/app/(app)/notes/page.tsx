'use client';

import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { NotebookPen, Plus } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { NoteEditor } from '@/features/notes/NoteEditor';
import { NoteList } from '@/features/notes/NoteList';
import { apiGet, apiSend, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { Note, Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';

const PAGE_SIZE = 15;

export default function NotesPage() {
  const org = useOrg();
  const router = useRouter();
  const queryClient = useQueryClient();
  const params = useListParams();
  const chosen = params.get('note');
  const page = params.page;
  const [keyword, setKeyword] = useState('');
  const query = useQuery({
    queryKey: ['notes', org.id, keyword, page],
    queryFn: () => apiGet<Page<Note>>(`/orgs/${org.id}/notes${toQuery({ keyword, page, pageSize: PAGE_SIZE })}`),
    refetchOnMount: 'always',
    placeholderData: keepPreviousData,
  });
  const notes = query.data?.items ?? [];
  const note = notes.find((item) => item.id === chosen) ?? notes[0];

  const open = (id: string) => router.replace(`/notes${toQuery({ page, note: id })}`, { scroll: false });
  const goToPage = (next: number) => router.replace(`/notes${toQuery({ page: next })}`, { scroll: false });
  const refresh = () => queryClient.invalidateQueries({ queryKey: ['notes'] });

  const create = useMutation({
    mutationFn: () => apiSend<Note>('POST', `/orgs/${org.id}/notes`, { title: 'Ghi chú mới', content: '' }),
    onSuccess: async (saved) => {
      setKeyword('');
      await refresh();
      // a new note is on the first page
      router.replace(`/notes?note=${saved.id}`, { scroll: false });
    },
  });
  const remove = useMutation({
    mutationFn: (id: string) => apiSend('DELETE', `/notes/${id}`),
    onSuccess: async () => {
      await refresh();
      router.replace('/notes');
    },
  });

  // the list follows the typing, and reopening a note shows what was typed before it reached the server
  function show(id: string, fields: Partial<Note>): void {
    queryClient.setQueriesData<Page<Note>>({ queryKey: ['notes'] }, (page) => {
      if (page === undefined) {
        return page;
      }
      return { ...page, items: page.items.map((item) => (item.id === id ? { ...item, ...fields } : item)) };
    });
  }

  return (
    // on a phone only one side shows: the note once it is picked, the list otherwise
    <div className={chosen ? 'notes reading' : 'notes'}>
      <NoteList
        notes={notes} activeId={note?.id ?? ''} keyword={keyword} isPending={query.isPending}
        total={query.data?.total ?? 0} page={query.data?.page ?? page} pageSize={PAGE_SIZE} onPage={goToPage}
        onSearch={(next) => { setKeyword(next); goToPage(1); }} onOpen={open} onCreate={() => create.mutate()}
      />
      {note && (
        <NoteEditor
          key={note.id} note={note} onChange={(fields) => show(note.id, fields)}
          onDelete={() => remove.mutate(note.id)} onClose={() => router.replace('/notes', { scroll: false })}
        />
      )}
      {!note && !query.isPending && (
        <section className="note-editor note-none">
          <span className="icon-tile av-0"><NotebookPen size={24} /></span>
          <p>Ghi lại điều cần nhớ trong công việc</p>
          <button type="button" className="btn primary" onClick={() => create.mutate()}><Plus size={16} />Ghi chú mới</button>
        </section>
      )}
    </div>
  );
}
