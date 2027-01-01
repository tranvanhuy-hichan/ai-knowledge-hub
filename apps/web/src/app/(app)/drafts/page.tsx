'use client';

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Search, Trash2 } from 'lucide-react';
import Link from 'next/link';
import { ConfirmButton, Empty, Loaded, Pagination } from '@/components/ui';
import { TEMPLATES, type Template } from '@/features/drafts/templates';
import { TemplateSheet } from '@/features/drafts/TemplateSheet';
import { apiGet, apiSend, toQuery } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { formatDate } from '@/lib/format';
import type { Page } from '@/lib/types';
import { useListParams } from '@/lib/useListParams';
import { useNavigation } from '@/components/shell/navigation';

interface DraftSummary { id: string; title: string; kind: string; updatedAt: string }

export default function DraftsPage() {
  const org = useOrg();
  const { navigate } = useNavigation();
  const queryClient = useQueryClient();
  const params = useListParams();
  const keyword = params.get('keyword');
  const path = `/orgs/${org.id}/drafts${toQuery({ keyword, page: params.page })}`;
  const query = useQuery({ queryKey: ['drafts', path], queryFn: () => apiGet<Page<DraftSummary>>(path), refetchOnMount: 'always' });

  const create = useMutation({
    mutationFn: (template: Template) => apiSend<DraftSummary>('POST', `/orgs/${org.id}/drafts`, {
      title: template.kind === 'Văn bản' ? 'Văn bản chưa đặt tên' : `${template.kind} mới`,
      kind: template.kind,
      content: template.content,
    }),
    onSuccess: (draft) => navigate(`/drafts/${draft.id}`),
  });
  const remove = useMutation({
    mutationFn: (id: string) => apiSend('DELETE', `/drafts/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['drafts'] }),
  });

  return (
    <>
      <div className="toolbar">
        <h1>Soạn thảo văn bản</h1>
        <span className="spacer" />
        <div className="search-input-wrap">
          <span className="search-input-icon"><Search size={16} /></span>
          <input placeholder="Tìm văn bản..." aria-label="Tìm văn bản" defaultValue={keyword} onChange={(e) => params.setFilter('keyword', e.target.value)} />
        </div>
      </div>
      <div className="template-strip">
        {TEMPLATES.map((template) => (
          <button key={template.kind} type="button" className="template" disabled={create.isPending} onClick={() => create.mutate(template)}>
            <TemplateSheet template={template} />
            {template.kind === 'Văn bản' ? 'Trang trắng' : template.kind}
          </button>
        ))}
      </div>
      {create.isError && <p className="error">{create.error.message}</p>}
      <Loaded query={query}>
        {(data) => (
          <>
            <div className="panel">
              {data.items.length === 0 && <Empty text="Chưa có văn bản nào. Chọn một mẫu ở trên để bắt đầu." />}
              {data.items.length > 0 && (
                <table className="table">
                  <thead><tr><th>Tên văn bản</th><th>Loại</th><th className="wide-only">Sửa lần cuối</th><th aria-label="Thao tác" /></tr></thead>
                  <tbody>
                    {data.items.map((draft) => (
                      <tr key={draft.id}>
                        <td><Link href={`/drafts/${draft.id}`}><b>{draft.title}</b></Link></td>
                        <td><span className="tag accent">{draft.kind}</span></td>
                        <td className="wide-only">{formatDate(draft.updatedAt)}</td>
                        <td className="row-action">
                          <ConfirmButton label="Xóa" message={`Xóa văn bản "${draft.title}"?`} icon={<Trash2 size={16} />} iconOnly className="btn sm ghost danger icon-only" onConfirm={() => remove.mutate(draft.id)} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
            <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={params.setPage} />
          </>
        )}
      </Loaded>
    </>
  );
}
