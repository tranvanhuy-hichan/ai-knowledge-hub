import Link from 'next/link';
import { Empty, ListSkeleton, PanelHead } from '@/components/ui';
import { formatDue, isOverdue, PRIORITY_LABELS, stateLabel } from '@/features/tasks/constants';
import { Progress } from '@/features/tasks/TaskCard';
import type { Task } from '@/lib/types';

const SHOWN = 5;

export function TaskPanel({ title, tasks, emptyText, isPending }: { title: string; tasks: Task[]; emptyText: string; isPending?: boolean }) {
  return (
    <section className="panel">
      <PanelHead title={title} href="/tasks" />
      {isPending && <ListSkeleton rows={3} />}
      {!isPending && tasks.length === 0 && <Empty text={emptyText} />}
      {tasks.slice(0, SHOWN).map((task) => (
        <Link key={task.id} className="row-link task-summary" href={`/tasks?task=${task.id}`}>
          <span className={`state-pill ${task.state}`}>{stateLabel(task.state)}</span>
          {task.priority !== 'normal' && <span className={`priority ${task.priority}`}>{PRIORITY_LABELS[task.priority]}</span>}
          <span className="grow truncate" title={task.name}>{task.name}</span>
          {task.dueDate && <span className={isOverdue(task) ? 'due late' : 'due'}>{formatDue(task.dueDate)}</span>}
          <Progress value={task.progress} />
        </Link>
      ))}
    </section>
  );
}
