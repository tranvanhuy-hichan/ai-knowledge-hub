import type { LucideIcon } from 'lucide-react';
import Link from 'next/link';
import { Empty, ListSkeleton, PanelHead } from '@/components/ui';
import { formatDay } from '@/lib/format';

export interface LinkRow { id: string; href: string; title: string; note: string }

/** A short list of things to reopen. */
export function LinkPanel({ title, allHref, icon: Icon, rows, emptyText, isPending }: {
  title: string; allHref: string; icon: LucideIcon; rows: LinkRow[]; emptyText: string; isPending?: boolean;
}) {
  return (
    <section className="panel">
      <PanelHead title={title} href={allHref} />
      {isPending && <ListSkeleton rows={3} />}
      {!isPending && rows.length === 0 && <Empty text={emptyText} />}
      {rows.map((row) => (
        <Link key={row.id} className="row-link" href={row.href}>
          <Icon size={16} />
          <span className="grow truncate" title={row.title}>{row.title}</span>
          <small>{formatDay(row.note)}</small>
        </Link>
      ))}
    </section>
  );
}
