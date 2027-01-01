import { FileText, Library, SquareKanban, UserRound, type LucideIcon } from 'lucide-react';
import { Empty } from '@/components/ui';
import { ACTION_LABELS, avatarClass, formatDay, initials } from '@/lib/format';
import type { Activity } from '@/lib/types';

export const ACTIVITY_KINDS: { value: string; label: string; icon?: LucideIcon }[] = [
  { value: '', label: 'Tất cả' },
  { value: 'document', label: 'Tài liệu', icon: FileText },
  { value: 'kb', label: 'Kho', icon: Library },
  { value: 'task', label: 'Công việc', icon: SquareKanban },
  { value: 'member', label: 'Tài khoản', icon: UserRound },
];

function groupByDay(items: Activity[]): { day: string; items: Activity[] }[] {
  const groups: { day: string; items: Activity[] }[] = [];
  for (const item of items) {
    const day = formatDay(item.createdAt);
    const last = groups[groups.length - 1];
    if (last && last.day === day) {
      last.items.push(item);
      continue;
    }
    groups.push({ day, items: [item] });
  }
  return groups;
}

function Row({ item }: { item: Activity }) {
  const kind = item.action.split('.')[0];
  const Icon = ACTIVITY_KINDS.find((entry) => entry.value === kind)?.icon ?? FileText;
  const isRemoval = /deleted|removed|unshared/.test(item.action);
  return (
    <li className="event">
      <time>{new Date(item.createdAt).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })}</time>
      <span className={isRemoval ? 'event-icon removal' : `event-icon kind-${kind}`}><Icon size={14} /></span>
      <span className={`avatar xs ${avatarClass(item.userName)}`}>{initials(item.userName)}</span>
      <span className="event-text">
        <b>{item.userName}</b> {ACTION_LABELS[item.action] ?? item.action}
        {item.targetName && <span className="event-target">{item.targetName}</span>}
      </span>
    </li>
  );
}

export function Timeline({ items }: { items: Activity[] }) {
  if (items.length === 0) {
    return <div className="panel"><Empty text="Không có hoạt động nào" /></div>;
  }
  return (
    <>
      {groupByDay(items).map((group) => (
        <section key={group.day} className="day">
          <h2>{group.day}<span className="muted">{group.items.length} hoạt động</span></h2>
          <ol className="panel">{group.items.map((item) => <Row key={item.id} item={item} />)}</ol>
        </section>
      ))}
    </>
  );
}
