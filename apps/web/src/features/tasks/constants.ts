import type { Task, TaskState } from '@/lib/types';

export const COLUMNS: { state: TaskState; label: string }[] = [
  { state: 'todo', label: 'Cần làm' },
  { state: 'doing', label: 'Đang làm' },
  { state: 'review', label: 'Chờ duyệt' },
  { state: 'done', label: 'Hoàn thành' },
];

export const PRIORITY_LABELS: Record<Task['priority'], string> = { normal: 'Bình thường', high: 'Gấp', urgent: 'Khẩn' };

export function stateLabel(state: TaskState): string {
  return COLUMNS.find((column) => column.state === state)?.label ?? state;
}

export function formatDue(value: string): string {
  return value.split('-').reverse().join('/');
}

export function isOverdue(task: Task): boolean {
  if (task.dueDate === null || task.state === 'done') {
    return false;
  }
  // dates compare as text: both are year-month-day in local time
  return task.dueDate < new Date().toLocaleDateString('sv-SE');
}
