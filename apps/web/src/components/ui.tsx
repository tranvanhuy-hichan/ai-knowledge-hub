'use client';

import { ChevronLeft, ChevronRight, Inbox, X } from 'lucide-react';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';

export function PageTitle({ title, children }: { title: string; children?: React.ReactNode }) {
  return (
    <div className="topline">
      <h1>{title}</h1>
      {children && <div className="topline-actions">{children}</div>}
    </div>
  );
}

export function PanelHead({ title, href, children }: { title: string; href?: string; children?: React.ReactNode }) {
  return (
    <div className="panel-head">
      <h2 className="grow">{title}</h2>
      {href && <Link className="btn sm ghost" href={href}>Xem tất cả<ChevronRight size={16} /></Link>}
      {children}
    </div>
  );
}

export function ListSkeleton({ rows = 6 }: { rows?: number }) {
  return (
    <div className="col panel-body" aria-busy="true">
      {Array.from({ length: rows }, (_, index) => <span key={index} className="skeleton-shimmer" style={{ height: 18 }} />)}
    </div>
  );
}

interface QueryLike<T> { data: T | undefined; isError: boolean; error: Error | null; refetch: () => unknown }

export function Loaded<T>({ query, children }: { query: QueryLike<T>; children: (data: T) => React.ReactNode }) {
  if (query.isError) {
    return (
      <div className="empty">
        <span className="error">{query.error?.message}</span>
        <button type="button" className="btn" onClick={() => query.refetch()}>Thử lại</button>
      </div>
    );
  }
  if (query.data === undefined) {
    return <ListSkeleton />;
  }
  return <>{children(query.data)}</>;
}

export function Empty({ text }: { text: string }) {
  return <div className="empty"><Inbox className="icon" />{text}</div>;
}

// first, last and the neighbours of the current page; 0 stands for the pages left out
function pageNumbers(page: number, pageCount: number): number[] {
  const numbers: number[] = [];
  for (let number = 1; number <= pageCount; number += 1) {
    const isShown = number === 1 || number === pageCount || Math.abs(number - page) <= 1;
    if (isShown) {
      numbers.push(number);
    } else if (numbers[numbers.length - 1] !== 0) {
      numbers.push(0);
    }
  }
  return numbers;
}

export function Pagination({ page, pageSize, total, onChange }: {
  page: number; pageSize: number; total: number; onChange: (page: number) => void;
}) {
  const pageCount = Math.max(1, Math.ceil(total / pageSize));
  useEffect(() => {
    if (page > pageCount) {
      onChange(pageCount);
    }
  }, [page, pageCount, onChange]);
  if (pageCount <= 1) {
    return null;
  }
  return (
    <nav className="pager" aria-label="Phân trang">
      <span className="pager-info num">{(page - 1) * pageSize + 1}–{Math.min(page * pageSize, total)} trong {total}</span>
      <div className="pager-group">
        <button type="button" aria-label="Trang trước" disabled={page <= 1} onClick={() => onChange(page - 1)}><ChevronLeft size={16} /></button>
        {pageNumbers(page, pageCount).map((number, index) => {
          if (number === 0) {
            return <span key={`gap-${index}`} className="pager-gap">…</span>;
          }
          return (
            <button key={number} type="button" className="pager-number num" aria-current={number === page ? 'page' : undefined} onClick={() => onChange(number)}>
              {number}
            </button>
          );
        })}
        <span className="pager-short num">{page} / {pageCount}</span>
        <button type="button" aria-label="Trang sau" disabled={page >= pageCount} onClick={() => onChange(page + 1)}><ChevronRight size={16} /></button>
      </div>
    </nav>
  );
}

export function Modal({ title, onClose, onSubmit, footer, children }: {
  title: string;
  onClose: () => void;
  onSubmit?: (form: FormData) => void;
  footer?: React.ReactNode;
  children: React.ReactNode;
}) {
  useEffect(() => {
    function closeOnEscape(event: KeyboardEvent): void {
      if (event.key === 'Escape') {
        onClose();
      }
    }
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, [onClose]);

  return (
    <div className="dialog-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <form
        className="dialog"
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onSubmit={(event) => {
          event.preventDefault();
          event.stopPropagation();
          onSubmit?.(new FormData(event.currentTarget));
        }}
      >
        <div className="dialog-head">
          <h2>{title}</h2>
          <button type="button" className="btn sm ghost icon-only" aria-label="Đóng" onClick={onClose}><X size={18} /></button>
        </div>
        <div className="dialog-body">{children}</div>
        <div className="dialog-foot">{footer ?? <button type="button" className="btn" onClick={onClose}>Đóng</button>}</div>
      </form>
    </div>
  );
}

/** A button that asks before doing something that cannot be undone. */
export function ConfirmButton({ label, icon, message, className, iconOnly = false, onConfirm }: {
  label: string;
  icon: React.ReactNode;
  message: string;
  className: string;
  iconOnly?: boolean;
  onConfirm: () => void;
}) {
  const [isAsking, setAsking] = useState(false);
  const close = () => setAsking(false);

  function confirm(): void {
    close();
    onConfirm();
  }

  return (
    <>
      <button type="button" className={className} aria-label={label} title={label} onClick={() => setAsking(true)}>
        {icon}{!iconOnly && label}
      </button>
      {/* a portal: the button may sit inside a form, and a dialog is itself a form */}
      {isAsking && createPortal(
        <Modal
          title={label}
          onClose={close}
          footer={(
            <>
              <button type="button" className="btn" onClick={close}>Đóng</button>
              <button type="button" className="btn solid-danger" onClick={confirm}>{label}</button>
            </>
          )}
        >
          <span>{message}</span>
        </Modal>,
        document.body,
      )}
    </>
  );
}
