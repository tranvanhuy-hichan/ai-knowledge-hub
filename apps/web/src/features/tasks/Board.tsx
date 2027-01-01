'use client';

import {
  DndContext, DragOverlay, KeyboardSensor, MouseSensor, TouchSensor, useDroppable, useSensor, useSensors,
  type DragEndEvent, type DragStartEvent,
} from '@dnd-kit/core';
import { useRef, useState } from 'react';
import { Pagination } from '@/components/ui';
import type { Task, TaskState } from '@/lib/types';
import { COLUMNS } from './constants';
import { CardFace, TaskCard } from './TaskCard';

export interface ColumnData { items: Task[]; total: number; isPending: boolean; page: number; pageSize: number }

function Column({ state, label, data, dragged, onOpen, onPage }: {
  state: TaskState; label: string; data: ColumnData; dragged: Task | null; onOpen: (id: string) => void;
  onPage: (state: TaskState, page: number) => void;
}) {
  const drop = useDroppable({ id: state });
  const canTake = dragged !== null && dragged.moves.includes(state);
  let className = 'column';
  if (canTake) {
    className = drop.isOver ? 'column target over' : 'column target';
  }
  return (
    <section ref={drop.setNodeRef} className={className} aria-label={label}>
      <header className={`column-head ${state}`}><h3>{label}</h3><span className="count">{data.total}</span></header>
      {data.isPending && <span className="skeleton-shimmer" style={{ height: 96 }} />}
      {data.items.map((task) => <TaskCard key={task.id} task={task} onOpen={() => onOpen(task.id)} />)}
      {!data.isPending && data.items.length === 0 && <p className="column-empty">Kéo việc vào đây</p>}
      <Pagination page={data.page} pageSize={data.pageSize} total={data.total} onChange={(page) => onPage(state, page)} />
    </section>
  );
}

export function Board({ columns, onOpen, onMove, onPage }: {
  columns: Record<TaskState, ColumnData>;
  onOpen: (id: string) => void;
  onMove: (task: Task, target: TaskState) => void;
  onPage: (state: TaskState, page: number) => void;
}) {
  const board = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(0);
  const [dragged, setDragged] = useState<Task | null>(null);
  // a small distance or a short press, so that a click still opens the card and a swipe still scrolls
  const sensors = useSensors(
    useSensor(MouseSensor, { activationConstraint: { distance: 6 } }),
    useSensor(TouchSensor, { activationConstraint: { delay: 200, tolerance: 8 } }),
    useSensor(KeyboardSensor, { keyboardCodes: { start: ['Space'], cancel: ['Escape'], end: ['Space'] } }),
  );

  function start(event: DragStartEvent): void {
    setDragged(event.active.data.current?.task ?? null);
  }

  function end(event: DragEndEvent): void {
    setDragged(null);
    const task: Task | undefined = event.active.data.current?.task;
    const target = event.over?.id as TaskState | undefined;
    if (task && target && task.moves.includes(target)) {
      onMove(task, target);
    }
  }

  return (
    <DndContext id="task-board" sensors={sensors} onDragStart={start} onDragEnd={end} onDragCancel={() => setDragged(null)}>
      <div className="board-switch" role="group" aria-label="Trạng thái công việc">
        {COLUMNS.map(({ state, label }, index) => (
          <button key={state} type="button" aria-pressed={active === index}
            onClick={() => board.current?.children[index].scrollIntoView({ block: 'nearest', inline: 'start' })}>
            {label}
          </button>
        ))}
      </div>
      <div className="kanban" ref={board} onScroll={({ currentTarget }) => {
        const step = (currentTarget.scrollWidth - currentTarget.clientWidth) / (COLUMNS.length - 1);
        if (step > 0) setActive(Math.round(currentTarget.scrollLeft / step));
      }}>
        {COLUMNS.map((column) => <Column key={column.state} {...column} data={columns[column.state]} dragged={dragged} onOpen={onOpen} onPage={onPage} />)}
      </div>
      <DragOverlay dropAnimation={null}>{dragged && <div className="task lifted"><CardFace task={dragged} /></div>}</DragOverlay>
    </DndContext>
  );
}
