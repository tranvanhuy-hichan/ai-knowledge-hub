export function formatDate(value: string): string {
  return new Date(value).toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' });
}

export function formatDay(value: string): string {
  const day = new Date(value);
  day.setHours(0, 0, 0, 0);
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const days = Math.round((today.getTime() - day.getTime()) / 86_400_000);
  if (days <= 0) {
    return 'Hôm nay';
  }
  if (days === 1) {
    return 'Hôm qua';
  }
  if (days < 30) {
    return `${days} ngày trước`;
  }
  return day.toLocaleDateString('vi-VN');
}

export function formatSize(bytes: number): string {
  if (bytes < 1024 * 1024) {
    return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  }
  return `${(bytes / 1024 / 1024).toFixed(1).replace('.', ',')} MB`;
}

export function initials(name: string): string {
  const parts = name.trim().split(/\s+/);
  return parts.slice(-2).map((part) => part[0]?.toUpperCase()).join('');
}

/** One of eight solid colours, stable for a given name (same rule as MeetMind). */
export function avatarClass(name: string): string {
  let hash = 0;
  for (const letter of name) {
    hash = (hash * 31 + letter.charCodeAt(0)) >>> 0;
  }
  // the low bits barely change between similar names, so mix in the higher ones
  const mixed = (hash ^ (hash >>> 7) ^ (hash >>> 15)) >>> 0;
  return `av-${mixed % 8}`;
}

export const KB_ROLE_LABELS: Record<string, string> = { viewer: 'Người xem', editor: 'Biên tập', manager: 'Quản lý' };
export const ORG_ROLE_LABELS: Record<string, string> = { owner: 'Chủ sở hữu', admin: 'Quản trị viên', member: 'Thành viên' };
export const STATUS_LABELS: Record<string, string> = {
  queued: 'Đang chờ', processing: 'Đang xử lý', ready: 'Sẵn sàng', failed: 'Lỗi',
};
export const ACTION_LABELS: Record<string, string> = {
  'kb.created': 'tạo kho', 'kb.updated': 'sửa kho', 'kb.deleted': 'xóa kho', 'kb.shared': 'chia sẻ kho',
  'kb.unshared': 'gỡ chia sẻ kho', 'document.uploaded': 'tải lên', 'document.updated': 'sửa tài liệu',
  'document.deleted': 'xóa tài liệu', 'member.invited': 'mời', 'member.role_changed': 'đổi vai trò thành viên',
  'member.removed': 'gỡ thành viên', 'member.created': 'tạo tài khoản', 'member.password_reset': 'đặt lại mật khẩu',
  'document.read_requested': 'yêu cầu đọc', 'task.created': 'giao việc', 'task.completed': 'hoàn thành việc',
};

export function canEdit(role: string): boolean {
  return role === 'editor' || role === 'manager';
}
