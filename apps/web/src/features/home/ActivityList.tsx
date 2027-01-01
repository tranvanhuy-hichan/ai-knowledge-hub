import { FileText } from 'lucide-react';
import { Empty } from '@/components/ui';
import { ACTIVITY_KINDS } from '@/features/activity/Timeline';
import { ACTION_LABELS, formatDate } from '@/lib/format';
import type { Dashboard } from '@/lib/types';

export function ActivityList({ activity }: { activity: Dashboard['activity'] }) {
  if (activity.length === 0) {
    return <Empty text="Chưa có hoạt động" />;
  }
  return (
    <div>
      {activity.map((item) => {
        const kind = item.action.split('.')[0];
        const Icon = ACTIVITY_KINDS.find((entry) => entry.value === kind)?.icon ?? FileText;
        return (
          <div className="feed" key={item.id}>
            <span className={`event-icon kind-${kind}`}><Icon size={14} /></span>
            <div className="grow">
              <b>{item.userName}</b> {ACTION_LABELS[item.action] ?? item.action} {item.targetName}
              <small>{formatDate(item.createdAt)}</small>
            </div>
          </div>
        );
      })}
    </div>
  );
}
