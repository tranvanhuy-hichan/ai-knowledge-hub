'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { EyeOff } from 'lucide-react';
import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import { ConfirmButton, Loaded, PageTitle } from '@/components/ui';
import { wikiKind } from '@/features/wiki/kinds';
import { useWikiLinks } from '@/features/wiki/linkify';
import { apiGet, apiSend } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { WikiArticle } from '@/lib/types';

export default function WikiArticlePage() {
  const { id } = useParams<{ id: string }>();
  const org = useOrg();
  const router = useRouter();
  const queryClient = useQueryClient();
  const link = useWikiLinks(id);
  const query = useQuery({ queryKey: ['wiki', 'page', id], queryFn: () => apiGet<WikiArticle>(`/wiki/${id}`) });
  const hide = useMutation({
    mutationFn: () => apiSend('DELETE', `/wiki/${id}`),
    onSuccess: () => {
      queryClient.removeQueries({ queryKey: ['wiki'] });
      router.replace('/wiki');
    },
  });

  return (
    <Loaded query={query}>
      {(page) => {
        const type = wikiKind(page.kind);
        const summaries = page.sources.filter((source) => source.summary !== '');
        return (
          <>
            <PageTitle title={page.title}>
              <span className="tag accent wiki-kind">{type.label}</span>
              {org.role !== 'member' && (
                <ConfirmButton label="Ẩn trang" message="Ẩn trang này với mọi người?" icon={<EyeOff size={16} />} className="btn" onConfirm={() => hide.mutate()} />
              )}
            </PageTitle>
            {hide.error && <p className="error">{hide.error.message}</p>}
            <div className="wiki-layout">
              <article className="panel wiki-article">
                {summaries.length > 0 && (
                  <section className="wiki-lead">
                    {summaries.slice(0, 3).map((source) => <p key={source.documentId}>{link(source.summary)}</p>)}
                    <small>Tóm lược do AI viết, hãy đối chiếu với trích dẫn bên dưới.</small>
                  </section>
                )}
                {page.sources.map((source) => (
                  <section key={source.documentId}>
                    <h2><Link href={`/documents/${source.documentId}`}>{source.heading}</Link></h2>
                    <ul>
                      {source.excerpts.map((item, index) => (
                        <li key={index}>{link(item.text)} <span className="wiki-page-number">tr. {item.pageNumber}</span></li>
                      ))}
                    </ul>
                  </section>
                ))}
              </article>
              {page.related.length > 0 && (
                <aside className="panel wiki-related">
                  <h2>Liên quan</h2>
                  {page.related.map((item) => {
                    const Icon = wikiKind(item.kind).icon;
                    return <Link key={item.id} href={`/wiki/${item.id}`}><Icon size={15} /><span className="truncate">{item.title}</span></Link>;
                  })}
                </aside>
              )}
            </div>
          </>
        );
      }}
    </Loaded>
  );
}
