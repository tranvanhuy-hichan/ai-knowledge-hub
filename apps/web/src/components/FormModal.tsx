'use client';

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Modal } from './ui';

// A dialog with a form: locks the button while saving, shows the server's message, refreshes the lists.
export function FormModal<T>({ title, submitLabel = 'Lưu', onSubmit, onDone, onClose, children }: {
  title: string;
  submitLabel?: string;
  onSubmit: (form: FormData) => Promise<T>;
  onDone?: (result: T) => void;
  onClose: () => void;
  children: React.ReactNode;
}) {
  const queryClient = useQueryClient();
  const save = useMutation({
    mutationFn: onSubmit,
    onSuccess: (result) => {
      queryClient.invalidateQueries();
      onClose();
      onDone?.(result);
    },
  });

  return (
    <Modal
      title={title}
      onClose={onClose}
      onSubmit={(form) => save.mutate(form)}
      footer={(
        <>
          <button type="button" className="btn" onClick={onClose}>Đóng</button>
          <button type="submit" className="btn primary" disabled={save.isPending}>{save.isPending ? 'Đang xử lý' : submitLabel}</button>
        </>
      )}
    >
      {children}
      {save.isError && <span className="error">{save.error.message}</span>}
    </Modal>
  );
}
