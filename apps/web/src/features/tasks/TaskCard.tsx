'use client';

import { useDraggable } from '@dnd-kit/core';
import { CalendarDays } from 'lucide-react';
import { avatarClass, initials } from '@/lib/format';
import type { Task } from '@/lib/types';
import { formatDue, isOverdue, PRIORITY_LABELS } from './constants';

export function Progress({ value }: { value: number }) {
  return (
    <span className="progress">
      <span className="progress-track" role="progressbar" aria-label="Tiến độ" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100}>
        <i style={{ width: `${value}%` }} />
      </span>
      <b className="num">{value}%</b>
    </span>
  );
}

export function CardFace({ task }: { task: Task }) {
  return (
    <>
      {task.priority !== 'normal' && <span className={`priority ${task.priority}`}>{PRIORITY_LABELS[task.priority]}</span>}
      <b className="task-name">{task.name}</b>
      {task.description && <p>{task.description}</p>}
      <Progress value={task.progress} />
      <span className="task-foot">
        {task.dueDate && (
          <span className={isOverdue(task) ? 'due late' : 'due'}>
            <CalendarDays size={13} />{formatDue(task.dueDate)}{isOverdue(task) && ' · Quá hạn'}
          </span>
        )}
        {task.assigneeName && (
          <span className={`avatar xs ${avatarClass(task.assigneeName)}`} title={`Người nhận: ${task.assigneeName}`}>{initials(task.assigneeName)}</span>
        )}
      </span>
    </>
  );
}

export function TaskCard({ task, onOpen }: { task: Task; onOpen: () => void }) {
  const drag = useDraggable({ id: task.id, data: { task }, disabled: task.moves.length === 0 });
  return (
    <div
      ref={drag.setNodeRef} {...drag.attributes} {...drag.listeners}
      className={drag.isDragging ? 'task dragging' : 'task'}
      onClick={onOpen}
      onKeyDown={(event) => {
        if (event.key === 'Enter') {
          onOpen();
          return;
        }
        drag.listeners?.onKeyDown?.(event);
      }}
    >
      <CardFace task={task} />
    </div>
  );
}
